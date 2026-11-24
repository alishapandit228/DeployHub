"""Validate inputs before passing them to Git, Docker, or the proxy."""
import json
import re
import subprocess
import tempfile
from pathlib import Path


def repository(value):
    if re.fullmatch(r"sample:(static|vite|fastapi|flask|express|custom|broken|unhealthy|crash)", value):
        return value
    if not re.fullmatch(r"https://github\.com/[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", value):
        raise ValueError("Enter an HTTPS GitHub repository URL")
    if value.rsplit("/", 1)[1] in {".", "..", ".git"}:
        raise ValueError("Invalid repository name")
    return value


def branch_name(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,199}", value):
        raise ValueError("Invalid branch")
    if subprocess.run(["git", "check-ref-format", "--branch", value], capture_output=True).returncode:
        raise ValueError("Invalid branch")
    return value


def checkout(source, branch, dest, *, samples=Path("/samples"), token=None):
    source = repository(source)
    if source.startswith("sample:"):
        source = str(samples / (source.split(":")[1] + ".git"))
    env = {"PATH": "/usr/bin:/bin", "GIT_TERMINAL_PROMPT": "0"}
    with tempfile.TemporaryDirectory() as private:
        if token:
            helper = Path(private) / "askpass"
            helper.write_text('#!/bin/sh\ncase "$1" in *Username*) echo x-access-token ;; *) printf "%s\\n" "$DEPLOYHUB_GIT_TOKEN" ;; esac\n')
            helper.chmod(0o700)
            env.update(GIT_ASKPASS=str(helper), DEPLOYHUB_GIT_TOKEN=token)
        subprocess.run(["git", "-c", "credential.helper=", "-c", "http.followRedirects=false",
                        "clone", "--quiet", "--depth", "1", "--single-branch", "--branch",
                        branch_name(branch), "--", source, str(dest)], check=True, timeout=100,
                       capture_output=True, env=env)
    return subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()


def build_root(repo, relative):
    if Path(relative).is_absolute():
        raise ValueError("Root directory must be relative")
    target = (repo / relative).resolve()
    if not target.is_relative_to(repo.resolve()) or not target.is_dir():
        raise ValueError("Root directory is outside the checkout or missing")
    for path in target.rglob("*"):
        if path.is_symlink():
            raise ValueError("Symlinks are unsupported in deployment sources")
    return target


def detect(root):
    if (root / "Dockerfile").is_file():
        return "custom"
    if (root / "package.json").is_file():
        pkg = json.loads((root / "package.json").read_text())
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        if "vite" in deps:
            return "vite"
        if "react-scripts" in deps:
            return "react"
        return "node"
    metadata = "\n".join(p.read_text().lower() for p in (root / "requirements.txt", root / "pyproject.toml") if p.is_file())
    for framework in ("fastapi", "flask"):
        if re.search(r"\b" + framework + r"\b", metadata):
            return framework
    if (root / "index.html").is_file():
        return "static"
    raise ValueError("Unsupported application framework")


def dockerfile(root, framework, cfg):
    port = cfg["port"]
    if framework == "custom":
        return (root / "Dockerfile").read_text()
    if framework == "static":
        base = "FROM caddy:2-alpine\nWORKDIR /srv\nCOPY . ."
        start = f"caddy file-server --root /srv --listen :{port}"
    elif framework in {"node", "vite", "react"}:
        base = "FROM node:22-alpine\nWORKDIR /app\nCOPY . .\nRUN " + ("npm ci" if (root / "package-lock.json").exists() else "npm install")
        if framework in {"vite", "react"}:
            out = "dist" if framework == "vite" else "build"
            base += "\nRUN " + (cfg.get("build_command") or "npm run build")
            base += f"\nFROM caddy:2-alpine\nCOPY --from=0 /app/{out} /srv"
            start = f"caddy file-server --root /srv --listen :{port}"
        else:
            start = "npm start"
    else:
        base = "FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install --no-cache-dir " + ("-r requirements.txt" if (root / "requirements.txt").exists() else ".")
        start = f"python -m uvicorn main:app --host 0.0.0.0 --port {port}" if framework == "fastapi" else f"python -m flask --app app run --host=0.0.0.0 --port={port}"
    if cfg.get("build_command") and framework not in {"vite", "react"}:
        base += "\nRUN " + cfg["build_command"]
    return base + "\nCMD " + json.dumps(["sh", "-c", "exec " + (cfg.get("start_command") or start)]) + "\n"


STAGES = ("QUEUED", "CLONING", "DETECTING", "BUILDING", "STARTING", "HEALTH_CHECKING", "CONFIGURING_ROUTE", "LIVE")
ACTIVE = STAGES[:-1]


def transition(old, new):
    if old in ACTIVE and (new in {"CANCELLED", "FAILED"} or new == STAGES[STAGES.index(old) + 1]):
        return new
    if (old, new) in {("LIVE", "SUPERSEDED"), ("SUPERSEDED", "ROLLED_BACK"), ("ROLLED_BACK", "SUPERSEDED")}:
        return new
    raise ValueError(f"Invalid deployment transition {old} to {new}")
