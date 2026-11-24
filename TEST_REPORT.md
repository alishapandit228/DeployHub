# Validation report

| Check | Result |
| --- | --- |
| Backend pytest with disposable PostgreSQL, Redis and a live Caddy binary | 23 passed |
| Frontend Vitest | 2 passed |
| TypeScript and Vite production build | Passed with a bundle-size warning |
| Compose startup, image builds, deployed application URLs and rollback | Pending on a Docker host |
| Real GitHub OAuth, installation and push delivery | Pending external configuration |
