# DeployHub

DeployHub is a local platform for deploying trusted applications from GitHub. Its React console sends deployment requests to FastAPI. PostgreSQL stores deployment state, Celery workers use Docker BuildKit to build application images, and Caddy routes a project hostname to a healthy container.

## Start locally

Use a Linux Docker Engine with Compose v2 and Buildx. On Windows, run the following in your WSL2 Ubuntu terminal with Docker integration enabled. Python 3 is required for initial configuration.

```sh
git clone https://github.com/alishapandit228/DeployHub.git
cd DeployHub
python3 scripts/configure.py
docker compose up --build -d
docker compose ps
```

Run the configuration script once. Keep the generated .env private and back it up securely. Open [the console](http://localhost:8080), register a developer account, select **New project**, choose the bundled static sample, enter a unique hostname and deploy. Open the project URL after the deployment reaches **LIVE**. API documentation is available at [localhost:8080/api/docs](http://localhost:8080/api/docs).

To check the path from registration to a real HTTP response automatically, run `python3 scripts/smoke.py` against a running stack. It creates a disposable developer account and deletes its sample project after success. On failure it leaves the project for diagnosis. Check services with `docker compose logs --tail=100 worker api gateway`. Stop the stack with `docker compose stop`.

## Operator configuration

- Create an administrator interactively with `docker compose exec api python -m backend.admin`.
- To enable a trusted external repository, add its full HTTPS GitHub URL to the comma-separated TRUSTED_REPOSITORIES setting in .env and rerun Compose. The built-in samples work without GitHub credentials.
- Optional GitHub App integration reads GITHUB_APP_SLUG, GITHUB_CLIENT_ID, GITHUB_CLIENT_SECRET and GITHUB_WEBHOOK_SECRET. The local callback is `http://localhost:8080/api/v1/github/callback`. The push webhook path is `/api/v1/webhook` and requires a reachable endpoint.
- Workers have Docker daemon access. Use a dedicated local Docker environment for trusted developers and approved source code. Keep the console bound to loopback.

## Verification

See [TEST_REPORT.md](TEST_REPORT.md) for executed checks and [PROJECT_PLAN.md](PROJECT_PLAN.md) for pending acceptance work. The static smoke test requires real containers. The bundled examples also include Vite, FastAPI, Flask, Express, a custom Dockerfile and failure cases.

Run frontend checks from frontend with `npm ci`, `npm test` and `npm run build`. For backend tests, use an isolated PostgreSQL database and Redis-compatible broker. Set DATABASE_URL, BROKER_URL, JWT_SECRET and ENCRYPTION_KEY, install backend/requirements.txt and pytest, run `alembic upgrade head`, then `python -m pytest -q`. Set CADDY_BIN to a Caddy executable to include live route switching in the suite.
