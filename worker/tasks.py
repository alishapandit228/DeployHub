import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import docker
import httpx
from celery import Celery
from sqlalchemy import select, text

from backend.models import Deployment, Log, Project, Session, now
from backend.security import unseal
from worker.source import ACTIVE, build_root, checkout, detect, dockerfile, transition

jobs = Celery("deployhub", broker=os.environ["BROKER_URL"], backend=os.environ["BROKER_URL"])
jobs.conf.update(worker_prefetch_multiplier=1, result_expires=90,
                 beat_schedule={"process": {"task": "worker.tasks.process", "schedule": 3, "options":{"expires":3}}})
LABEL = "io.deployhub.project"


class Cancelled(Exception):
    pass


def check(s,d):
    s.refresh(d)
    if d.cancel:
        raise Cancelled()


def stage(s, d, name):
    check(s,d)
    d.state = transition(d.state, name)
    s.add(Log(deployment=d.id,message=name))
    s.commit()


def redact(line, values):
    for value in sorted(filter(None, values), key=len, reverse=True):
        line = line.replace(value, "[redacted]")
    return line[:4096]


def build(s, d, root, tag, values):
    cmd = ["docker","buildx","build","--load","--progress=plain","--label",f"{LABEL}={d.project}","-t",tag,"."]
    with tempfile.TemporaryFile() as output:
        proc = subprocess.Popen(cmd,cwd=root,stdout=output,stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic()+600
            with open(f"/proc/self/fd/{output.fileno()}", "rb") as reader:
                count = 0
                while True:
                    check(s,d)
                    if time.monotonic()>deadline:
                        raise TimeoutError("Build exceeded ten minutes")
                    data = reader.readline(4096)
                    if data:
                        if count < 4000:
                            s.add(Log(deployment=d.id,message=redact(data.decode(errors="replace").rstrip(),values)))
                            s.commit()
                        count += 1
                    elif proc.poll() is not None:
                        break
                    else:
                        time.sleep(.15)
            if proc.wait():
                raise RuntimeError("Docker build failed")
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()


def route(s, p, target, port, candidate=False, remove=False, *, transport=None):
    route_id = ("probe" if candidate else "app") + str(p.id)
    host = (f"check-{p.id}.internal" if candidate else p.slug+".localhost")
    path = "/config/apps/http/servers/main/routes"
    rule = {"@id":route_id,"match":[{"host":[host]}],"handle":[{"handler":"reverse_proxy","upstreams":[{"dial":f"{target}:{port}"}]}],"terminal":True}
    with httpx.Client(transport=transport or httpx.HTTPTransport(uds="/admin/caddy.sock"),base_url="http://localhost") as c:
        exists = c.get("/id/"+route_id)
        if exists.status_code not in {200,404}:
            exists.raise_for_status()
        if remove:
            if exists.is_success:
                c.delete("/id/"+route_id).raise_for_status()
        elif exists.is_success:
            c.patch("/id/"+route_id,json=rule).raise_for_status()
        else:
            c.put(path+"/0",json=rule).raise_for_status()
    return host


def healthy(host,path,tries):
    for _ in range(tries):
        try:
            response = httpx.get("http://gateway:8080"+path,headers={"Host":host},timeout=2,trust_env=False)
            if 200<=response.status_code<400:
                return
        except httpx.HTTPError:
            pass
        time.sleep(1)
    raise RuntimeError("Application health check failed")


def owned(client,p,cid):
    container = client.containers.get(cid)
    if container.labels.get(LABEL) != str(p.id):
        raise RuntimeError("Resource ownership mismatch")
    return container


def network(client,p):
    name = f"deployhub-project-{p.id}"
    try:
        net = client.networks.get(name)
    except docker.errors.NotFound:
        net = client.networks.create(name,labels={LABEL:str(p.id)},internal=True)
    if net.attrs["Labels"].get(LABEL)!=str(p.id):
        raise RuntimeError("Network ownership mismatch")
    gateway = client.containers.get("deployhub-gateway")
    if gateway.labels.get("io.deployhub.gateway")!="true":
        raise RuntimeError("Unexpected gateway")
    if gateway.id not in (net.attrs.get("Containers") or {}):
        net.connect(gateway)
    return name


def restore(s,p):
    previous = s.get(Deployment,p.live) if p.live else None
    if previous:
        route(s,p,f"dh-{p.id}-{previous.id}",json.loads(previous.config)["port"])
    else:
        route(s,p,"",0,remove=True)


def cleanup_candidate(client,p,d):
    name = f"dh-{p.id}-{d.id}"
    try:
        owned(client,p,name).remove(force=True)
    except docker.errors.NotFound:
        pass
    try:
        image = client.images.get(f"deployhub/{p.slug}:{d.id}")
        if image.labels.get(LABEL)==str(p.id):
            client.images.remove(f"deployhub/{p.slug}:{d.id}")
    except docker.errors.ImageNotFound:
        pass


def execute(s,p,d,client):
    cfg = json.loads(d.config)
    env = unseal(d.secrets)
    name = f"dh-{p.id}-{d.id}"
    tag = f"deployhub/{p.slug}:{d.id}"
    stage(s,d,"CLONING")
    if not p.source.startswith("sample:") and p.source.removesuffix(".git").lower() not in {v.strip().removesuffix(".git").lower() for v in os.getenv("TRUSTED_REPOSITORIES","").split(",")}:
        raise ValueError("Operator must approve this source in TRUSTED_REPOSITORIES")
    if shutil.disk_usage(tempfile.gettempdir()).free < 512 * 1024**2:
        raise RuntimeError("Insufficient worker disk space")
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)/"source"
        from backend.github import credentials
        token = credentials(s,p.owner) if not p.source.startswith("sample:") else None
        d.commit = checkout(p.source,p.branch,repo,token=token)
        s.commit()
        shutil.rmtree(repo/".git")
        stage(s,d,"DETECTING")
        root = build_root(repo,cfg["root"])
        d.framework = detect(root)
        (root/"Dockerfile").write_text(dockerfile(root,d.framework,cfg))
        s.commit()
        stage(s,d,"BUILDING")
        build(s,d,root,tag,env.values())
    d.image = client.images.get(tag).id
    s.commit()
    stage(s,d,"STARTING")
    container = client.containers.run(tag,name=name,detach=True,network=network(client,p),
                environment={**env,"PORT":str(cfg["port"])},labels={LABEL:str(p.id)},
                mem_limit=f"{cfg['memory']}m",memswap_limit=f"{cfg['memory']}m",nano_cpus=int(cfg["cpu"]*1e9),
                pids_limit=128,cap_drop=["ALL"],security_opt=["no-new-privileges:true"],
                log_config=docker.types.LogConfig(type="json-file",config={"max-size":"2m","max-file":"2"}))
    d.container = container.id
    s.commit()
    stage(s,d,"HEALTH_CHECKING")
    host = route(s,p,name,cfg["port"],candidate=True)
    healthy(host,cfg["health"],15)
    stage(s,d,"CONFIGURING_ROUTE")
    host = route(s,p,name,cfg["port"])
    healthy(host,cfg["health"],3)
    previous = s.get(Deployment,p.live) if p.live else None
    if previous:
        previous.state = transition(previous.state,"SUPERSEDED")
    d.state=transition(d.state,"LIVE")
    p.live=d.id
    d.finished=now()
    s.commit()
    if previous:
        owned(client,p,previous.container).stop(timeout=4)
        trim(s,p,client)


@jobs.task(ignore_result=True)
def process():
    # A session-level advisory lock also covers commits between deployment stages.
    # Losing the worker connection releases it and allows a replacement to reconcile.
    from backend.models import engine
    with engine.connect() as connection:
        if not connection.scalar(text("SELECT pg_try_advisory_lock(591117)")):
            return
        try:
            with Session(bind=connection) as s:
                connection.commit()
                d=s.scalar(select(Deployment).where(Deployment.state.in_(ACTIVE)).order_by(Deployment.id).limit(1))
                if d is None:
                    return
                p=s.get(Project,d.project)
                client=docker.from_env(timeout=15)
                try:
                    if d.state!="QUEUED":
                        raise RuntimeError("Interrupted deployment")
                    execute(s,p,d,client)
                except Exception as err:
                    s.rollback()
                    s.refresh(d)
                    if d.state not in ACTIVE:
                        raise
                    if d.state=="CONFIGURING_ROUTE":
                        restore(s,p)
                    cleanup_candidate(client,p,d)
                    d.state=transition(d.state,"CANCELLED" if isinstance(err,Cancelled) else "FAILED")
                    d.finished=now()
                    s.add(Log(deployment=d.id,message=redact(str(err) or d.state,unseal(d.secrets).values())))
                    s.commit()
                finally:
                    route(s,p,"",0,candidate=True,remove=True)
                    client.close()
        finally:
            connection.execute(text("SELECT pg_advisory_unlock(591117)"))
            connection.commit()


def inspect_runtime(client,p,d):
    c=owned(client,p,d.container)
    state=c.attrs["State"]
    data={"state":"RUNNING" if state["Running"] else "STOPPED","started":state["StartedAt"],
          "health":state.get("Health",{}).get("Status", "unknown"),"cpu":None,"memory":None,"limit":None,"rx":None,"tx":None}
    if state["Running"]:
        stats=c.stats(stream=False)
        cpu=stats["cpu_stats"]
        prior=stats["precpu_stats"]
        used=cpu["cpu_usage"]["total_usage"]-prior.get("cpu_usage",{}).get("total_usage",0)
        total=cpu.get("system_cpu_usage",0)-prior.get("system_cpu_usage",0)
        mem=stats["memory_stats"]
        net=list(stats.get("networks",{}).values())
        data.update(cpu=round(100*used*cpu.get("online_cpus",1)/total,2) if total>0 and prior.get("system_cpu_usage") else None,
                    memory=mem.get("usage"),limit=mem.get("limit"),rx=sum(n["rx_bytes"] for n in net),tx=sum(n["tx_bytes"] for n in net))
        try:
            healthy(p.slug+".localhost",json.loads(d.config)["health"],1)
            data["health"]="healthy"
        except RuntimeError:
            data.update(state="UNHEALTHY",health="unhealthy")
    return c,data


@jobs.task
def runtime(pid):
    with Session() as s, docker_client() as client:
        p=s.get(Project,pid)
        d=s.get(Deployment,p.live) if p and p.live else None
        if not d:
            return {"state":"UNKNOWN","logs":[]}
        c,data=inspect_runtime(client,p,d)
        data["logs"]=[redact(line,unseal(d.secrets).values()) for line in c.logs(tail=150,timestamps=True).decode(errors="replace").splitlines()]
        return data


from contextlib import contextmanager
from datetime import timedelta
from backend.models import Audit, Sample, Setting
from sqlalchemy import delete, func


@contextmanager
def docker_client():
    client=docker.from_env(timeout=12)
    try:
        yield client
    finally:
        client.close()


def trim(s,p,client):
    setting=s.get(Setting,"retained_versions")
    limit=setting.value if setting else 3
    old=list(s.scalars(select(Deployment).where(Deployment.project==p.id,Deployment.state=="SUPERSEDED",Deployment.container.is_not(None)).order_by(Deployment.finished.desc())))
    for d in old[max(0,limit-1):]:
        cleanup_candidate(client,p,d)
        d.container=None
        s.commit()


@jobs.task
def operate(pid,action,did):
    with Session.begin() as s, docker_client() as client:
        # Transaction lock competes with the dispatcher session lock.
        if not s.scalar(text("SELECT pg_try_advisory_xact_lock(591117)")):
            raise RuntimeError("A deployment is in progress")
        p=s.scalar(select(Project).where(Project.id==pid).with_for_update())
        if not p:
            raise ValueError("Project not found")
        live=s.get(Deployment,p.live) if p.live else None
        if action=="delete":
            route(s,p,"",0,remove=True)
            route(s,p,"",0,candidate=True,remove=True)
            for d in s.scalars(select(Deployment).where(Deployment.project==pid)):
                cleanup_candidate(client,p,d)
            for net in client.networks.list(filters={"label":f"{LABEL}={pid}"}):
                gateway=client.containers.get("deployhub-gateway")
                if gateway.id in (net.attrs.get("Containers") or {}):
                    net.disconnect(gateway)
                net.remove()
            s.delete(p)
        elif action=="rollback":
            d=s.get(Deployment,did)
            if not live or not d or d.project!=pid or d.state!="SUPERSEDED" or not d.container:
                raise ValueError("Version unavailable")
            c=owned(client,p,d.container)
            port=json.loads(d.config)["port"]
            path=json.loads(d.config)["health"]
            c.start()
            try:
                probe=route(s,p,c.name,port,candidate=True)
                healthy(probe,path,10)
                healthy(route(s,p,c.name,port),path,3)
                live.state=transition(live.state,"SUPERSEDED")
                d.state=transition(d.state,"ROLLED_BACK")
                p.live=did
                s.flush()
            except Exception:
                restore(s,p)
                c.stop(timeout=3)
                raise
            finally:
                route(s,p,"",0,candidate=True,remove=True)
            owned(client,p,live.container).stop(timeout=4)
        elif action in {"start","stop","restart"} and live:
            c=owned(client,p,live.container)
            if action=="start":
                c.start()
            elif action=="stop":
                c.stop(timeout=4)
            else:
                c.restart(timeout=4)
        else:
            raise ValueError("Action unavailable")
        return {"action":action,"project":pid}


@jobs.task(ignore_result=True)
def sample_usage():
    with Session() as s, docker_client() as client:
        for p in s.scalars(select(Project).where(Project.live.is_not(None))):
            try:
                _,data=inspect_runtime(client,p,s.get(Deployment,p.live))
            except (docker.errors.DockerException,RuntimeError):
                continue
            s.add(Sample(project=p.id,data=json.dumps(data)))
        s.execute(delete(Sample).where(Sample.created < now()-timedelta(hours=24)))
        s.execute(delete(Log).where(Log.created < now()-timedelta(days=7)))
        s.commit()


@jobs.task
def host():
    import psutil
    from redis import Redis
    with Session() as s,docker_client() as client:
        return {"cpu_percent":psutil.cpu_percent(interval=.25),"memory_percent":psutil.virtual_memory().percent,
                "disk_percent":psutil.disk_usage("/").percent,"running_managed_containers":len(client.containers.list(filters={"label":LABEL})),
                "queued":s.scalar(select(func.count(Deployment.id)).where(Deployment.state=="QUEUED")),
                "active":s.scalar(select(func.count(Deployment.id)).where(Deployment.state.in_(ACTIVE[1:]))),
                "database":bool(s.scalar(select(1))),"broker":Redis.from_url(os.environ["BROKER_URL"]).ping(),
                "docker":client.ping(),"worker":True,"gateway":httpx.get("http://gateway:8080/api/v1/health",headers={"Host":"localhost"},trust_env=False).is_success}


jobs.conf.beat_schedule["sample"]={"task":"worker.tasks.sample_usage","schedule":60,"options":{"expires":30}}
jobs.conf.task_routes={"worker.tasks.runtime":{"queue":"operations"},"worker.tasks.operate":{"queue":"operations"},
                       "worker.tasks.host":{"queue":"operations"},"worker.tasks.sample_usage":{"queue":"operations"}}
