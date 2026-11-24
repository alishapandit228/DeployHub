"""Integration tests use the configured disposable PostgreSQL and Redis databases."""
import hashlib
import hmac
import json
import os
import secrets
import time
from uuid import uuid4

import jwt
from fastapi.testclient import TestClient
from sqlalchemy import select
from backend.api import app, origin
from backend.models import Deployment, Project, Session
from backend.security import key

BASE="/api/v1"


def account():
    c=TestClient(app)
    body={"email":uuid4().hex+"@example.org","password":secrets.token_urlsafe(20)}
    assert c.post(BASE+"/register",json=body).status_code==201
    return c,body


def project(client,source="sample:static"):
    res=client.post(BASE+"/projects",json={"slug":"app-"+uuid4().hex[:12],"source":source})
    assert res.status_code==201,res.text
    return BASE+"/projects/"+str(res.json()["id"])


def test_sessions():
    c,body=account()
    assert c.get(BASE+"/me").json()["admin"] is False
    assert c.post(BASE+"/register",json=body).status_code==409
    stale=c.cookies["refresh"]
    assert c.post(BASE+"/refresh").status_code==200 and stale!=c.cookies["refresh"]
    stolen=TestClient(app)
    stolen.cookies.set("refresh",stale)
    assert stolen.post(BASE+"/refresh").status_code==401
    access=c.cookies["access"]
    assert c.post(BASE+"/logout").status_code==200
    c.cookies.set("access",access)
    assert c.get(BASE+"/me").status_code==401
    assert c.post(BASE+"/login",json={**body,"password":"incorrect password"}).status_code==401
    assert c.post(BASE+"/login",json=body).status_code==200
    expired=TestClient(app)
    expired.cookies.set("access",jwt.encode({"exp":int(time.time())-1,"aud":"deployhub","sid":"invalid"},key,algorithm="HS256"))
    assert expired.get(BASE+"/me").status_code==401


def test_project_scope_and_configuration():
    owner,_=account()
    other,_=account()
    p=project(owner)
    assert other.get(p).status_code==404 and other.post(p+"/deployments").status_code==404
    assert other.get(BASE+"/admin/users").status_code==403
    assert other.get(BASE+"/projects").json()==[]
    assert owner.post(p+"/deployments",headers={"origin":"http://evil.localhost:8080"}).status_code==403
    assert owner.put(p+"/config",json={"port":80}).status_code==422
    secret=secrets.token_urlsafe(16)
    assert owner.patch(p+"/environment",json={"TOKEN":secret}).status_code==200
    assert secret not in owner.get(p).text
    with Session() as s:
        assert secret not in s.get(Project,int(p.rsplit("/",1)[1])).secrets
    first=owner.post(p+"/deployments",headers={"Idempotency-Key":"test"})
    assert first.status_code==202
    did=first.json()["id"]
    assert owner.post(p+"/deployments",headers={"Idempotency-Key":"test"}).json()["id"]==did
    assert owner.post(p+"/deployments").status_code==409
    assert other.get(p+f"/deployments/{did}/logs").status_code==404
    from starlette.websockets import WebSocketDisconnect
    import pytest
    with pytest.raises(WebSocketDisconnect):
        with other.websocket_connect(p+f"/deployments/{did}/stream",headers={"origin":origin}):
            pass
    with owner.websocket_connect(p+f"/deployments/{did}/stream",headers={"origin":origin}) as ws:
        assert ws.receive_json()["state"]=="QUEUED"
    assert owner.post(p+f"/deployments/{did}/cancel").json()["cancel_requested"]
    assert owner.delete(p+"/environment/TOKEN").json()==[]


def test_webhook(monkeypatch):
    secret=secrets.token_hex(32)
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET",secret)
    c,_=account()
    source="https://github.com/sample/"+uuid4().hex
    p=project(c,source)
    assert c.put(p+"/config",json={"automatic":True}).status_code==200
    body=json.dumps({"ref":"refs/heads/main","repository":{"html_url":source}}).encode()
    heads={"X-Github-Event":"push","X-Github-Delivery":uuid4().hex}
    assert c.post(BASE+"/webhook",content=body,headers=heads).status_code==403
    heads["X-Hub-Signature-256"]="sha256="+hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
    assert len(c.post(BASE+"/webhook",content=body,headers=heads).json()["queued"])==1
    assert c.post(BASE+"/webhook",content=body,headers=heads).json()["duplicate"]
    assert len(c.get(p+"/deployments").json())==1
