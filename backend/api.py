import asyncio
import json
import os
import re
import secrets
from typing import Annotated, Literal

from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response, WebSocket
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as DB
from redis import Redis

from backend.models import Audit, Deployment, Log, Login, Project, Session, User
from backend.security import authenticate, db, hasher, issue, refresh_session, seal, unseal
from worker.source import ACTIVE, branch_name, repository

app = FastAPI(title="DeployHub", docs_url="/api/docs", openapi_url="/api/openapi.json")
prefix = "/api/v1"
S = Annotated[DB, Depends(db)]
origin = os.getenv("PLATFORM_ORIGIN", "http://localhost:8080")
dummy = hasher.hash(secrets.token_hex(20))


@app.middleware("http")
async def verify_origin(request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"} and request.headers.get("origin") not in {None, origin}:
        return JSONResponse({"detail": "Untrusted request origin"}, status_code=403)
    return await call_next(request)


def current(req: Request, s: S):
    return authenticate(s, req.cookies.get("access"))


U = Annotated[User, Depends(current)]


def project(s, u, pid, lock=False):
    query = select(Project).where(Project.id == pid)
    p = s.scalar(query.with_for_update() if lock else query)
    if not p or not (u.admin or p.owner == u.id):
        raise HTTPException(404, "Project not found")
    return p


def deployment(s, p, did):
    d = s.get(Deployment, did)
    if not d or d.project != p.id:
        raise HTTPException(404, "Deployment not found")
    return d


def serialize(obj, fields):
    return {name: getattr(obj, name) for name in fields.split()}


class Credentials(BaseModel):
    email: str = Field(max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=10, max_length=256)


def limit(request):
    redis = Redis.from_url(os.environ["BROKER_URL"], socket_timeout=2)
    # Caddy overwrites this header. The API service has no host port.
    addr = request.headers.get("X-Real-IP") or request.client.host
    k = "login-attempts:" + addr
    count = redis.eval("local n=redis.call('incr',KEYS[1]); if n==1 then redis.call('expire',KEYS[1],60) end; return n", 1, k)
    if count > 30:
        raise HTTPException(429, "Try again in one minute")


@app.get(prefix + "/health")
def health(s: S):
    s.execute(select(1))
    return {"database": "ready"}


@app.post(prefix + "/register", status_code=201)
def register(body: Credentials, req: Request, res: Response, s: S):
    limit(req)
    user = User(email=body.email.lower(), password=hasher.hash(body.password))
    s.add(user)
    try:
        s.flush()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return issue(s, res, user)


@app.post(prefix + "/login")
def login(body: Credentials, req: Request, res: Response, s: S):
    limit(req)
    user = s.scalar(select(User).where(User.email == body.email.lower()))
    try:
        hasher.verify(user.password if user else dummy, body.password)
    except VerifyMismatchError:
        raise HTTPException(401, "Invalid credentials")
    return issue(s, res, user)


@app.post(prefix + "/refresh")
def refresh(req: Request, res: Response, s: S):
    session = refresh_session(s, req.cookies.get("refresh"))
    return issue(s, res, s.get(User, session.user), session)


@app.post(prefix + "/logout")
def logout(req: Request, res: Response, s: S):
    if req.cookies.get("refresh"):
        s.delete(refresh_session(s, req.cookies["refresh"]))
        s.commit()
    res.delete_cookie("refresh")
    res.delete_cookie("access")
    return {"signed_out": True}


@app.get(prefix + "/me")
def me(u: U):
    return serialize(u, "id email admin")


class Config(BaseModel):
    automatic: bool = False
    root: str = Field(default=".", max_length=200)
    port: int = Field(default=8080, ge=1024, le=65535)
    health: str = Field(default="/", pattern=r"^/[a-zA-Z0-9_./-]*$")
    cpu: float = Field(default=0.5, ge=0.1, le=1)
    memory: int = Field(default=192, ge=32, le=512)
    build_command: str = Field(default="", max_length=512, pattern=r"^[^\r\n]*$")
    start_command: str = Field(default="", max_length=512, pattern=r"^[^\r\n]*$")


class NewProject(BaseModel):
    slug: str = Field(pattern=r"^[a-z][a-z0-9-]{0,38}[a-z0-9]$")
    source: str
    branch: str = "main"
    config: Config = Field(default_factory=Config)
    _source = field_validator("source")(repository)
    _branch = field_validator("branch")(branch_name)


def public_project(p):
    return dict(**serialize(p, "id owner slug source branch live suspended"), config=json.loads(p.config),
                env_keys=sorted(unseal(p.secrets)), url=f"http://{p.slug}.localhost:8080" if p.live else None)


@app.get(prefix + "/projects")
def projects(s: S, u: U):
    query = select(Project).order_by(Project.id.desc())
    return [public_project(p) for p in s.scalars(query if u.admin else query.where(Project.owner == u.id))]


@app.post(prefix + "/projects", status_code=201)
def create(body: NewProject, s: S, u: U):
    from sqlalchemy import func
    s.scalar(select(User.id).where(User.id == u.id).with_for_update())
    quota = s.get(Setting,"projects_per_user")
    if s.scalar(select(func.count(Project.id)).where(Project.owner==u.id)) >= (quota.value if quota else 5):
        raise HTTPException(409,"Project quota reached")
    p = Project(owner=u.id, slug=body.slug, source=body.source, branch=body.branch,
                config=body.config.model_dump_json(), secrets=seal({}))
    s.add(p)
    try:
        s.commit()
    except IntegrityError:
        raise HTTPException(409, "Hostname already taken")
    return public_project(p)


@app.get(prefix + "/projects/{pid}")
def detail(pid: int, s: S, u: U):
    return public_project(project(s, u, pid))


@app.put(prefix + "/projects/{pid}/config")
def configure(pid: int, body: Config, s: S, u: U):
    p = project(s, u, pid, True)
    p.config = body.model_dump_json()
    s.commit()
    return public_project(p)


@app.put(prefix + "/projects/{pid}/environment")
def environment(pid: int, body: dict[str, str], s: S, u: U):
    if len(body) > 64 or any(not re.fullmatch(r"[A-Z_][A-Z0-9_]{0,99}", k) or len(v)>8192 or "\x00" in v for k,v in body.items()):
        raise HTTPException(422, "Invalid environment configuration")
    p = project(s, u, pid, True)
    p.secrets = seal(body)
    s.commit()
    return sorted(body)


fields = "id project state commit framework image container created finished"


def enqueue(s, p, key):
    if key:
        existing = s.scalar(select(Deployment).where(Deployment.project == p.id, Deployment.request_key == key))
        if existing:
            return existing
    if p.suspended or s.scalar(select(Deployment.id).where(Deployment.project == p.id, Deployment.state.in_(ACTIVE))):
        raise HTTPException(409, "Project suspended or deployment already in progress")
    row = Deployment(project=p.id, config=p.config, secrets=p.secrets, request_key=key)
    s.add(row)
    s.commit()
    return row


@app.post(prefix + "/projects/{pid}/deployments", status_code=202)
def deploy(pid: int, s: S, u: U, idempotency_key: Annotated[str | None, Header(max_length=128)] = None):
    return serialize(enqueue(s, project(s,u,pid,True), idempotency_key), fields)


@app.get(prefix + "/projects/{pid}/deployments")
def history(pid: int, s: S, u: U):
    project(s,u,pid)
    return [serialize(d, fields) for d in s.scalars(select(Deployment).where(Deployment.project==pid).order_by(Deployment.id.desc()).limit(100))]


@app.post(prefix + "/projects/{pid}/deployments/{did}/cancel")
def cancel(pid: int, did: int, s: S, u: U):
    p = project(s,u,pid,True)
    d = deployment(s,p,did)
    if d.state not in ACTIVE or d.state == "CONFIGURING_ROUTE":
        raise HTTPException(409, "Deployment can no longer be cancelled")
    d.cancel = True
    s.commit()
    return {"cancel_requested": True}


def logs(s, did, after):
    return [serialize(row, "id created message") for row in s.scalars(select(Log).where(Log.deployment==did, Log.id>after).order_by(Log.id).limit(500))]


@app.get(prefix + "/projects/{pid}/deployments/{did}/logs")
def build_logs(pid: int, did: int, s: S, u: U, after: int=0):
    deployment(s,project(s,u,pid),did)
    return logs(s,did,after)


@app.websocket(prefix + "/projects/{pid}/deployments/{did}/stream")
async def stream(ws: WebSocket, pid: int, did: int, after: int=0):
    if ws.headers.get("origin") != origin:
        await ws.close(code=1008)
        return
    accepted = False
    while True:
        try:
            with Session() as s:
                u = authenticate(s,ws.cookies.get("access"))
                d = deployment(s,project(s,u,pid),did)
                rows = logs(s,did,after)
                state = d.state
        except HTTPException:
            await ws.close(code=1008)
            return
        if not accepted:
            await ws.accept()
            accepted = True
        for row in rows:
            row["created"] = row["created"].isoformat()
            after = row["id"]
        await ws.send_json({"state":state,"logs":rows})
        if state not in ACTIVE and len(rows)<500:
            await ws.close()
            return
        await asyncio.sleep(1)


@app.get(prefix + "/admin/users")
def users(s:S,u:U):
    if not u.admin:
        raise HTTPException(403,"Administrator required")
    return [serialize(row,"id email admin") for row in s.scalars(select(User).order_by(User.id))]


from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
from backend import github
from backend.models import GitAccount, Hook, Setting, Sample
from worker.tasks import jobs


@app.get(prefix+"/github")
def integration(s:S,u:U):
    a=s.get(GitAccount,u.id)
    return {"login":a.login if a else None,"configured":bool(os.getenv("GITHUB_CLIENT_ID") and os.getenv("GITHUB_CLIENT_SECRET")),
            "install_url":"https://github.com/apps/"+os.getenv("GITHUB_APP_SLUG","")+"/installations/new" if os.getenv("GITHUB_APP_SLUG") else None}


@app.get(prefix+"/github/connect")
def connect(s:S,u:U):
    if not integration(s,u)["configured"]:
        raise HTTPException(503,"Configure the GitHub App first")
    state=secrets.token_urlsafe(32)
    Redis.from_url(os.environ["BROKER_URL"]).setex("oauth:"+state,600,str(u.id))
    response = RedirectResponse("https://github.com/login/oauth/authorize?"+urlencode({"client_id":os.environ["GITHUB_CLIENT_ID"],
                            "state":state,"redirect_uri":origin+prefix+"/github/callback"}))
    response.set_cookie("oauth_binding",state,httponly=True,samesite="lax",secure=os.getenv("COOKIE_SECURE")=="1",max_age=600,path=prefix+"/github/callback")
    return response


@app.get(prefix+"/github/callback")
def callback(code:str,state:str,s:S,req:Request):
    # GitHub's cross-site navigation carries the Lax OAuth binding cookie.
    binding = req.cookies.get("oauth_binding")
    if not binding or not secrets.compare_digest(binding,state):
        raise HTTPException(403,"Invalid browser binding")
    raw=Redis.from_url(os.environ["BROKER_URL"]).getdel("oauth:"+state)
    if not raw:
        raise HTTPException(403,"Invalid or expired OAuth state")
    uid=int(raw)
    data=github.oauth({"code":code,"redirect_uri":origin+prefix+"/github/callback"})
    login=github.get("/user",data["access_token"])["login"]
    s.merge(GitAccount(user=uid,login=login,credentials=seal(data)))
    s.commit()
    res=RedirectResponse("/github")
    res.delete_cookie("oauth_binding",path=prefix+"/github/callback")
    return res


@app.get(prefix+"/github/installations")
def installations(s:S,u:U):
    token=github.credentials(s,u.id)
    if not token:
        return []
    return [{"id":i["id"],"account":i["account"]["login"]} for i in github.get("/user/installations",token)["installations"]]


@app.get(prefix+"/github/installations/{iid}/repos")
def repos(iid:int,s:S,u:U,page:int=1):
    token=github.credentials(s,u.id)
    if not token:
        raise HTTPException(403,"Connect GitHub")
    rows=github.get(f"/user/installations/{iid}/repositories",token,{"page":page,"per_page":100})["repositories"]
    return [{"name":i["full_name"],"source":i["html_url"],"branch":i["default_branch"]} for i in rows]


@app.get(prefix+"/branches")
def branches(source:str,s:S,u:U,page:int=1):
    try:
        repository(source)
    except ValueError as e:
        raise HTTPException(422,str(e))
    if source.startswith("sample:"):
        return ["main"]
    name=source.removeprefix("https://github.com/").removesuffix(".git")
    return [i["name"] for i in github.get("/repos/"+name+"/branches",github.credentials(s,u.id),{"page":page,"per_page":100})]


@app.post(prefix+"/webhook",status_code=202)
async def hook(request:Request,s:S):
    body=await request.body()
    github.verify_signature(body,request.headers.get("x-hub-signature-256"),os.getenv("GITHUB_WEBHOOK_SECRET"))
    if request.headers.get("x-github-event")!="push":
        return {"ignored":True}
    delivery=request.headers.get("x-github-delivery","")
    if not re.fullmatch(r"[\w-]{1,120}",delivery):
        raise HTTPException(422,"Invalid delivery identifier")
    payload=json.loads(body)
    if payload.get("deleted"):
        return {"ignored":True}
    source=payload.get("repository",{}).get("html_url","")
    if s.get(Hook,delivery):
        return {"duplicate":True}
    s.add(Hook(delivery=delivery))
    try:
        s.flush()
    except IntegrityError:
        s.rollback()
        return {"duplicate":True}
    ids=[]
    for p in s.scalars(select(Project).where(Project.source.in_([source,source+".git"])).with_for_update()):
        cfg=json.loads(p.config)
        if cfg.get("automatic") and not p.suspended and payload.get("ref")=="refs/heads/"+p.branch:
            # Deploy current branch head, so an older delivery cannot restore an older revision.
            row=Deployment(project=p.id,config=p.config,secrets=p.secrets,request_key="hook:"+delivery)
            s.add(row)
            s.flush()
            ids.append(row.id)
    s.commit()
    return {"queued":ids}


def require_admin(u):
    if not u.admin:
        raise HTTPException(403,"Administrator required")


def call_worker(task,*args):
    from celery.exceptions import TimeoutError
    result=jobs.send_task(task,args=args,expires=30)
    try:
        return result.get(timeout=35,propagate=True)
    except TimeoutError:
        raise HTTPException(503,"Worker busy or unavailable. Refresh the project before retrying.")
    except Exception:
        raise HTTPException(409,"Worker could not complete the operation. Check the runtime and project state.")


@app.get(prefix+"/projects/{pid}/runtime")
def runtime(pid:int,s:S,u:U):
    project(s,u,pid)
    return call_worker("worker.tasks.runtime",pid)


@app.get(prefix+"/projects/{pid}/metrics")
def metrics(pid:int,s:S,u:U):
    project(s,u,pid)
    rows=s.scalars(select(Sample).where(Sample.project==pid).order_by(Sample.id.desc()).limit(120))
    return list(reversed([{"created":r.created,**json.loads(r.data)} for r in rows]))


@app.post(prefix+"/projects/{pid}/actions/{action}")
def operate(pid:int,action:Literal["start","stop","restart","rollback","delete"],s:S,u:U,did:int|None=None):
    p=project(s,u,pid)
    if p.suspended and not u.admin:
        raise HTTPException(409,"Project suspended")
    result=call_worker("worker.tasks.operate",pid,action,did)
    s.add(Audit(user=u.id,event=f"{action} project {pid}"))
    s.commit()
    return result


@app.get(prefix+"/admin/host")
def host(u:U):
    require_admin(u)
    return call_worker("worker.tasks.host")


@app.get(prefix+"/admin/audit")
def audit(s:S,u:U):
    require_admin(u)
    return [serialize(a,"id created user event") for a in s.scalars(select(Audit).order_by(Audit.id.desc()).limit(200))]


@app.put(prefix+"/admin/projects/{pid}/suspend")
def suspend(pid:int,enabled:bool,s:S,u:U):
    require_admin(u)
    p=project(s,u,pid,True)
    p.suspended=enabled
    s.add(Audit(user=u.id,event=f"Set suspended={enabled} on project {pid}"))
    s.commit()
    return public_project(p)


@app.get(prefix+"/admin/settings")
def settings(s:S,u:U):
    require_admin(u)
    return {k: (s.get(Setting,k).value if s.get(Setting,k) else v) for k,v in {"projects_per_user":5,"retained_versions":3}.items()}


@app.put(prefix+"/admin/settings/{name}")
def setting(name:Literal["projects_per_user","retained_versions"],value:int,s:S,u:U):
    require_admin(u)
    if not 1<=value<=20:
        raise HTTPException(422,"Choose a value from 1 to 20")
    s.merge(Setting(name=name,value=value))
    s.add(Audit(user=u.id,event=f"Set {name} to {value}"))
    s.commit()
    return settings(s,u)


@app.patch(prefix+"/projects/{pid}/environment")
def patch_env(pid:int,body:dict[str,str],s:S,u:U):
    p=project(s,u,pid,True)
    return environment(pid,{**unseal(p.secrets),**body},s,u)


@app.delete(prefix+"/projects/{pid}/environment/{name}")
def delete_env(pid:int,name:str,s:S,u:U):
    p=project(s,u,pid,True)
    values=unseal(p.secrets)
    values.pop(name,None)
    return environment(pid,values,s,u)


@app.put(prefix+"/account")
def update_account(body:Credentials,s:S,u:U):
    try:
        hasher.verify(u.password,body.password)
    except VerifyMismatchError:
        raise HTTPException(403,"Incorrect password")
    u.email=body.email.lower()
    try:
        s.commit()
    except IntegrityError:
        raise HTTPException(409,"Email already registered")
    return serialize(u,"id email admin")


@app.get(prefix+"/admin/deployments")
def all_deployments(s:S,u:U):
    require_admin(u)
    return [serialize(d,fields) for d in s.scalars(select(Deployment).order_by(Deployment.id.desc()).limit(200))]
