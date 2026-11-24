# Validation report

| Check | Result |
| --- | --- |
| Backend pytest with disposable PostgreSQL, Redis and a live Caddy binary | 23 passed |
| Frontend Vitest | 2 passed |
| TypeScript and Vite production build | Passed with a bundle-size warning |
| Compose startup, image builds, deployed application URLs and rollback | Pending on a Docker host |
| Real GitHub OAuth, installation and push delivery | Pending external configuration |
| Playwright discovery on Node 24 | One browser scenario discovered after switching the test files to CommonJS TypeScript |
| Playwright execution | Chromium exited before opening the page because the environment denied its socket call. Browser behavior remains unverified. |
| Local static deployment smoke script | Compiled successfully. End-to-end execution requires Docker Engine. |
