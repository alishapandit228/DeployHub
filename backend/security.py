import hashlib
import json
import os
import secrets
import time
from contextlib import contextmanager

import jwt
from argon2 import PasswordHasher
from cryptography.fernet import Fernet
from fastapi import HTTPException
from sqlalchemy import select

from backend.models import Login, Session, User

hasher = PasswordHasher()
cipher = Fernet(os.environ["ENCRYPTION_KEY"])
key = os.environ["JWT_SECRET"]
if len(key) < 32:
    raise RuntimeError("Generate a JWT secret of at least 32 characters")


def seal(values):
    return cipher.encrypt(json.dumps(values).encode()).decode()


def unseal(value):
    return json.loads(cipher.decrypt(value.encode()))


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def db():
    with Session() as session:
        yield session


def authenticate(session, access):
    try:
        claims = jwt.decode(access or "", key, algorithms=["HS256"], audience="deployhub")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Sign in required")
    login = session.get(Login, claims["sid"])
    if not login or login.expires <= time.time():
        raise HTTPException(401, "Session expired")
    return session.get(User, login.user)


def issue(session, response, user, login=None):
    token = secrets.token_urlsafe(48)
    if login is None:
        login = Login(id=secrets.token_hex(24), user=user.id, expires=time.time() + 604800)
        session.add(login)
    login.refresh = digest(token)
    session.commit()
    access = jwt.encode(dict(sid=login.id, aud="deployhub", exp=int(time.time()) + 900), key, algorithm="HS256")
    for name, value, age in [("access", access, 900), ("refresh", login.id + "." + token, int(login.expires-time.time()))]:
        response.set_cookie(name, value, httponly=True, secure=os.getenv("COOKIE_SECURE") == "1", samesite="strict", max_age=age)
    return {"id": user.id, "email": user.email, "admin": user.admin}


def refresh_session(session, raw):
    sid, _, token = (raw or "").partition(".")
    login = session.scalar(select(Login).where(Login.id == sid).with_for_update())
    if not login or login.expires <= time.time() or not secrets.compare_digest(login.refresh, digest(token)):
        raise HTTPException(401, "Invalid refresh token")
    return login
