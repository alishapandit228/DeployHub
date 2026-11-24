FROM docker:27-cli AS cli
FROM python:3.12-slim AS api
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY worker worker
COPY alembic.ini .
COPY migrations migrations
FROM api AS worker
COPY --from=cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=cli /usr/local/libexec/docker/cli-plugins/docker-buildx /usr/local/libexec/docker/cli-plugins/docker-buildx
COPY sample-apps /seed
RUN mkdir -p /samples && for source in /seed/*; do git -C "$source" init -qb main && git -C "$source" add . && git -C "$source" -c user.name=DeployHub -c user.email=sample@localhost commit -qm seed && git clone -q --bare "$source" "/samples/$(basename "$source").git"; done && rm -rf /seed
