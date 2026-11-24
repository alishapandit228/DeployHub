# Local infrastructure and costs

The Compose configuration uses the operator’s own Linux Docker host, disk and network. It provisions PostgreSQL, Valkey, Caddy, FastAPI, Celery and a React frontend locally. It creates no cloud resources. The sample workflow requires no GitHub App, paid domain, hosted database or container registry account.

Initial installation downloads dependencies and base images. Allow disk space for Docker layers, project images, logs and PostgreSQL data. Public registries and GitHub APIs can impose download or request limits. Cached images and the bundled Git repositories reduce repeated downloads. Electricity, storage hardware and internet access are supplied by the operator.

Docker Engine in Linux or WSL2 is the documented local route. Review the applicable license if choosing Docker Desktop. External hosting, domains and paid runners are outside this configuration. No hosted CI runner is configured.
