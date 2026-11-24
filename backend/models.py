import os
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(254), unique=True, nullable=False)
    password = Column(Text, nullable=False)
    admin = Column(Boolean, default=False, nullable=False)


class Login(Base):
    __tablename__ = "sessions"
    id = Column(String(64), primary_key=True)
    user = Column(ForeignKey("users.id"), nullable=False)
    refresh = Column(String(64), nullable=False)
    expires = Column(Float, nullable=False)


class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    owner = Column(ForeignKey("users.id"), nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    source = Column(Text, nullable=False)
    branch = Column(Text, nullable=False)
    config = Column(Text, nullable=False)
    secrets = Column(Text, nullable=False)
    live = Column(Integer)
    suspended = Column(Boolean, default=False, nullable=False)


class Deployment(Base):
    __tablename__ = "deployments"
    id = Column(Integer, primary_key=True)
    project = Column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    state = Column(String(32), nullable=False, default="QUEUED")
    created = Column(DateTime(timezone=True), default=now, nullable=False)
    finished = Column(DateTime(timezone=True))
    commit = Column(String(64))
    framework = Column(String(32))
    config = Column(Text, nullable=False)
    secrets = Column(Text, nullable=False)
    image = Column(Text)
    container = Column(Text)
    cancel = Column(Boolean, nullable=False, default=False)
    request_key = Column(Text)
    __table_args__ = (UniqueConstraint("project", "request_key"),)


class Log(Base):
    __tablename__ = "build_logs"
    id = Column(Integer, primary_key=True)
    deployment = Column(ForeignKey("deployments.id", ondelete="CASCADE"), nullable=False, index=True)
    created = Column(DateTime(timezone=True), default=now, nullable=False)
    message = Column(Text, nullable=False)


class Audit(Base):
    __tablename__ = "audit"
    id = Column(Integer, primary_key=True)
    user = Column(Integer)
    event = Column(Text, nullable=False)
    created = Column(DateTime(timezone=True), default=now, nullable=False)


class GitAccount(Base):
    __tablename__ = "github_accounts"
    user = Column(ForeignKey("users.id"), primary_key=True)
    credentials = Column(Text, nullable=False)
    login = Column(String(100), nullable=False)


class Hook(Base):
    __tablename__ = "webhook_events"
    delivery = Column(String(120), primary_key=True)
    created = Column(DateTime(timezone=True), default=now, nullable=False)


class Setting(Base):
    __tablename__ = "settings"
    name = Column(String(64), primary_key=True)
    value = Column(Integer, nullable=False)


class Sample(Base):
    __tablename__ = "usage_samples"
    id = Column(Integer, primary_key=True)
    project = Column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False,index=True)
    created = Column(DateTime(timezone=True), default=now, nullable=False)
    data = Column(Text, nullable=False)
