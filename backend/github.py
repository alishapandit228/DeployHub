import hashlib
import hmac
import os
import time
from urllib.parse import urlencode
import httpx
from fastapi import HTTPException
from backend.models import GitAccount
from backend.security import unseal, seal

API="https://api.github.com"


def verify_signature(body, signature, secret):
    if not secret or not hmac.compare_digest("sha256="+hmac.new(secret.encode(),body,hashlib.sha256).hexdigest(),signature or ""):
        raise HTTPException(403,"Invalid webhook signature")


def oauth(data):
    r=httpx.post("https://github.com/login/oauth/access_token",data={**data,
        "client_id":os.environ["GITHUB_CLIENT_ID"],"client_secret":os.environ["GITHUB_CLIENT_SECRET"]},headers={"Accept":"application/json"},timeout=10)
    r.raise_for_status()
    result=r.json()
    if "access_token" not in result:
        raise HTTPException(403,"GitHub authorization expired or revoked")
    result["until"]=time.time()+result.get("expires_in",31536000)
    return result


def credentials(s, uid):
    account=s.get(GitAccount,uid)
    if not account:
        return None
    data=unseal(account.credentials)
    if data["until"] < time.time()+60:
        if not data.get("refresh_token"):
            raise HTTPException(403,"Reconnect GitHub")
        data=oauth({"grant_type":"refresh_token","refresh_token":data["refresh_token"]})
        account.credentials=seal(data)
        s.commit()
    return data["access_token"]


def get(path,token=None,params=None):
    headers={"Authorization":"Bearer "+token} if token else {}
    res=httpx.get(API+path,headers=headers,params=params,timeout=12)
    if res.status_code>=400:
        raise HTTPException(403 if res.status_code in {401,403} else 404 if res.status_code==404 else 502,
                            "GitHub denied access or the resource is unavailable")
    return res.json()
