# MASTER DEVELOPMENT PROMPT — DEPLOYHUB

## 1. Role and responsibility

Act as a senior full-stack software engineer, cloud architect, DevOps engineer, database architect, cybersecurity engineer, QA engineer, UI/UX designer and technical project manager.

Your responsibility is to independently design, develop, integrate, test, debug and deliver a complete working project named **DeployHub — Automated Cloud Application Deployment Platform**.

DeployHub is a self-hosted Platform-as-a-Service (PaaS) inspired by Render, Railway, Vercel and Heroku.

I want you to work autonomously and deliver a complete, functional, integrated and tested project.

Do not simply explain how to build the project. Actually implement it by creating files, writing code, installing dependencies where permitted, executing commands, running tests and resolving errors.

Do not stop after creating the frontend, backend, architecture or development plan. Continue through all development phases until the project is complete or a genuine external blocker prevents further progress.

Make reasonable technical decisions independently. Do not repeatedly ask me for approval regarding routine development decisions.

---

## 2. Existing repository and workspace

Project name: DeployHub

GitHub repository:
https://github.com/alishapandit228/DeployHub

I have already created the GitHub repository and will open its cloned folder as your active workspace.

Requirements:

- Use the current workspace as the project root.
- Do not create another nested DeployHub folder.
- Inspect existing files before making changes.
- Inspect the existing Git configuration.
- Preserve existing working code, if any.
- Maintain a clean and professional repository structure.
- Create meaningful local Git commits after successfully tested milestones.
- Do not force-push or overwrite remote history.
- Do not push changes to GitHub without my approval.
- Never commit passwords, tokens, API keys or secrets.

---

## 3. Mandatory zero-cost development policy

My additional project infrastructure budget is strictly **₹0**.

The entire project must be developed, executed and tested locally using free and open-source software or services with suitable free usage limits.

Strict requirements:

- No paid APIs.
- No paid cloud services.
- No paid databases.
- No paid hosting services.
- No paid AI models.
- No paid monitoring services.
- No paid container registries.
- No credit card requirements.
- No paid domains.
- No subscriptions or trials requiring payment details.
- No AWS resource provisioning.
- No automatic activation of billable services.

Use the following free alternatives:

- Local WSL2 Ubuntu instead of AWS EC2.
- Self-hosted PostgreSQL instead of AWS RDS.
- Self-hosted Redis instead of AWS ElastiCache.
- Local filesystem instead of AWS S3.
- Local Docker images instead of AWS ECR.
- Caddy local HTTP routing instead of paid domains.
- Open-source monitoring instead of commercial monitoring services.
- GitHub free-tier features within applicable usage limits.

AWS deployment must remain strictly optional and documented for future use.

Use Docker Desktop only under applicable free personal or educational licensing, or use Docker Engine inside WSL2.

Select suitable free Redis licensing or a compatible open-source alternative such as Valkey if necessary.

If any technology requires payment, select a suitable free alternative before proceeding.

Maintain COST_REPORT.md containing:

- All technologies used.
- Licensing requirements.
- Free usage limitations.
- Potential charges.
- Free alternatives.
- Local infrastructure requirements.

The complete core MVP must be runnable without additional paid services.

---

## 4. Project objective

Build a platform where developers can connect their GitHub repositories, deploy applications automatically using Docker containers and receive accessible application URLs.

Example user workflow:

1. Developer registers on DeployHub.
2. Developer connects their GitHub account or enters a public GitHub repository URL.
3. Developer selects a repository.
4. Developer selects a branch.
5. DeployHub detects the application framework.
6. Developer configures environment variables and deployment settings.
7. Developer clicks Deploy.
8. DeployHub clones the repository.
9. DeployHub builds a Docker image.
10. DeployHub starts an application container.
11. DeployHub performs health checks.
12. DeployHub configures reverse proxy routing.
13. Developer receives a working application URL.
14. Developer monitors application logs and resource usage.
15. Future GitHub pushes can trigger automatic redeployment.

The project must perform actual deployments.

Do not create a simulated deployment platform, fake dashboard, hardcoded deployment statuses or randomly generated monitoring statistics.

---

## 5. Mandatory technology stack

### Frontend

- React.js
- TypeScript
- Vite
- Tailwind CSS
- Shadcn/UI
- React Router
- Axios
- TanStack Query
- Recharts
- xterm.js
- Lucide icons
- WebSocket

### Backend

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic
- Alembic
- Docker SDK for Python
- Git CLI
- HTTPX
- Pytest

### Database

- PostgreSQL

### Background processing

- Redis or compatible free alternative
- Celery

### Containerization

- Docker Engine
- Docker BuildKit
- Docker Compose

### Networking

- Caddy reverse proxy
- Docker networks
- Local hostname routing
- HTTP
- HTTPS when appropriate infrastructure is available
- WebSocket

### Authentication and security

- JWT access tokens
- Refresh-token rotation
- Argon2id password hashing
- GitHub OAuth
- GitHub App
- GitHub Webhooks
- Python Cryptography
- Role-based access control
- Container resource restrictions

### Monitoring

- Docker Stats API
- Python structured logging
- Application health checks
- Host resource monitoring
- Prometheus and Grafana as optional extensions

### Testing

- Pytest
- Vitest
- React Testing Library
- Playwright
- Integration testing
- End-to-end testing

### DevOps

- Git
- GitHub
- GitHub Actions
- WSL2
- Ubuntu Linux
- Docker Compose

### Optional future cloud deployment

- AWS EC2
- Terraform
- AWS S3
- AWS ECR

Do not require optional cloud technologies for local operation.

Use stable, compatible dependency versions and appropriate lockfiles.

Avoid unnecessary libraries, microservices, Kubernetes and complex infrastructure.

---

## 6. Development environment

My development environment is:

- Windows laptop
- VS Code
- Codex
- PowerShell
- WSL2 Ubuntu
- GitHub

Before implementation, inspect the available environment.

Check:

- Git
- Python
- Node.js
- npm
- WSL2
- Ubuntu
- Docker
- Docker Compose
- Docker daemon availability
- Available RAM
- Available disk space
- Required ports

If required software is missing, provide exact installation instructions and continue with independent tasks wherever possible.

Do not silently install system-level software or modify operating system settings without appropriate permission.

The platform should support a single-command startup after initial configuration:

    docker compose up --build -d

Provide PowerShell and Ubuntu instructions where applicable.

Optimize resource usage so that the platform can operate on a typical student laptop with 8–16 GB RAM.

Use limited build concurrency and configurable container resource limits.

---

## 7. System architecture

Implement a modular architecture with the following components:

### Control plane

Responsible for:

- Authentication
- User management
- Project management
- Deployment configuration
- Deployment scheduling
- Environment variables
- API endpoints
- Deployment state management

Use FastAPI and PostgreSQL.

### Execution plane

Responsible for:

- Repository cloning
- Framework detection
- Dockerfile generation
- Docker image building
- Container creation
- Container execution
- Health checks
- Deployment cleanup

Use Celery workers, Redis and Docker Engine.

### Routing layer

Responsible for:

- Application hostname management
- Reverse proxy routing
- Traffic switching
- Local application URLs
- Optional production HTTPS

Use Caddy.

### Monitoring layer

Responsible for:

- Deployment logs
- Application logs
- CPU usage
- Memory usage
- Container health
- Host resource monitoring

### Frontend

Responsible for:

- Developer dashboard
- Administrator dashboard
- Project configuration
- Deployment management
- Live logs
- Resource visualization

Keep the architecture modular, maintainable and suitable for future cloud deployment.

---

## 8. User roles

Implement two roles.

### Developer

A developer must be able to:

- Register.
- Log in.
- Log out.
- Manage account settings.
- Connect GitHub.
- Import public repositories.
- Import authorized private repositories.
- Select branches.
- Create projects.
- Configure applications.
- Manage environment variables.
- Deploy applications.
- View deployment progress.
- View build logs.
- View runtime logs.
- View application URLs.
- Monitor resource consumption.
- Start applications.
- Stop applications.
- Restart applications.
- Redeploy applications.
- Cancel deployments.
- Roll back deployments.
- View deployment history.
- Delete projects.

### Administrator

An administrator must be able to:

- View registered users.
- View all projects.
- View all deployments.
- Monitor host resources.
- Monitor running containers.
- View failed deployments.
- Configure resource quotas.
- Suspend projects.
- Manage platform settings.
- View audit logs.
- Manage platform-owned unused resources.

Implement backend authorization for every protected action.

Developers must never access another developer's projects, logs, environment variables or deployment controls without authorization.

Do not expose public administrator registration.

Provide a secure administrator initialization process.

---

## 9. Frontend and UI/UX requirements

Create a modern, professional, original developer-focused interface inspired by Render, Railway and Vercel.

Do not directly copy their branding or interface.

Design requirements:

- Professional cloud dashboard.
- Responsive layout.
- Dark mode and light mode.
- Sidebar navigation.
- Consistent typography.
- Clean spacing.
- Modern cards.
- Accessible components.
- Loading skeletons.
- Empty states.
- Error states.
- Toast notifications.
- Confirmation dialogs.
- Search and filtering where useful.
- Real-time deployment indicators.
- Terminal-style logs.
- Resource usage charts.

Create the following pages:

1. Landing page
2. Login page
3. Registration page
4. Developer dashboard
5. Create project page
6. GitHub integration page
7. Repository selection page
8. Deployment configuration page
9. Project overview page
10. Deployment details page
11. Deployment history page
12. Build logs page
13. Runtime logs page
14. Environment variables page
15. Resource monitoring page
16. Project settings page
17. Account settings page
18. Admin dashboard
19. Admin user management page
20. Admin infrastructure monitoring page
21. Admin deployment management page
22. Admin audit logs page
23. Platform settings page
24. Not-found and error pages

Every button, form, navigation link and action must work.

All operational information must come from actual backend APIs.

Do not leave placeholder pages or non-functional controls.

---

## 10. Authentication and authorization

Implement:

- User registration.
- Secure login.
- Logout.
- JWT access tokens.
- Refresh-token rotation.
- Session expiration.
- Password hashing using Argon2id.
- Protected backend routes.
- Protected frontend routes.
- Role-based authorization.
- Project ownership verification.
- Account settings.
- Secure administrator initialization.
- Authentication rate limiting.

Use secure token storage and appropriate cookie or token-handling mechanisms.

Never store plaintext passwords.

Never expose password hashes or refresh tokens through API responses.

Test expired tokens, invalid credentials, revoked sessions and unauthorized access.

---

## 11. GitHub integration

Implement genuine GitHub integration.

Support:

- GitHub OAuth authentication.
- GitHub App installation.
- Authorized repository listing.
- Public repositories.
- Authorized private repositories.
- Branch listing.
- Branch selection.
- Repository cloning.
- Commit SHA tracking.
- GitHub push events.
- Automatic redeployment.
- Webhook signature verification.
- Webhook deduplication.
- Repository access revocation handling.

Never expose GitHub tokens in the frontend, logs or repository.

Provide a public repository URL import mode that works without GitHub App credentials.

This mode must allow the core deployment workflow to be tested locally without external account authorization.

Document the exact GitHub App and OAuth configuration steps.

Do not invent credentials or create external applications without authorization.

For local webhook testing, implement signed test fixtures and documented event replay.

A real GitHub webhook requires a reachable endpoint. Document a suitable free tunneling option if available, but do not make an external tunnel mandatory for core local operation.

---

## 12. Supported application frameworks

Implement and test deployment support for:

### Static websites

- HTML
- CSS
- JavaScript

### Frontend applications

- React
- React with Vite

### Python applications

- FastAPI
- Flask

### JavaScript backend applications

- Node.js
- Express.js

### Containerized applications

- Existing Dockerfile from trusted repositories

Detect frameworks using:

- package.json
- requirements.txt
- pyproject.toml
- Dockerfile
- index.html
- Framework-specific configuration files

Allow users to configure:

- Repository branch.
- Root directory.
- Build command.
- Start command.
- Application port.
- Health check path.
- Environment variables.
- CPU limit.
- Memory limit.
- Automatic deployment preference.

Support frontend and backend applications as separate deployed services.

Do not claim support for frameworks that have not been implemented and tested.

Django, Next.js, Java Spring Boot and multi-container application orchestration may be documented as future extensions.

---

## 13. Core deployment engine

The deployment engine is the most important part of DeployHub.

Implement the following workflow:

1. Receive a deployment request.
2. Authenticate the user.
3. Validate project ownership.
4. Validate deployment configuration.
5. Check available resource quotas.
6. Create a deployment record in PostgreSQL.
7. Queue the deployment using Celery.
8. Clone the repository into an isolated temporary directory.
9. Resolve the exact Git commit SHA.
10. Detect the application framework.
11. Validate application configuration.
12. Use an existing Dockerfile or generate one from a supported template.
13. Build a real Docker image using BuildKit.
14. Capture actual build output.
15. Persist and stream build logs.
16. Create an application container.
17. Inject environment variables securely.
18. Apply CPU, memory and process restrictions.
19. Configure application networking.
20. Start the container.
21. Perform health checks.
22. Configure Caddy routing.
23. Verify that the application URL responds.
24. Mark the deployment as successful.
25. Clean up temporary build files.
26. Retain previous successful versions according to policy.

Use deployment-specific image tags and deterministic resource naming.

Record deployment duration, commit SHA, image identity, container identity and failure information.

Implement:

- Build timeouts.
- Deployment timeouts.
- Deployment cancellation.
- Retry handling.
- Concurrency control.
- Failure recovery.
- Resource cleanup.
- Deployment idempotency.
- Validated state transitions.

Prevent simultaneous conflicting deployments of the same project.

A failed deployment must never replace an existing healthy application.

---

## 14. Deployment lifecycle

Implement the following deployment states:

- QUEUED
- CLONING
- DETECTING
- BUILDING
- STARTING
- HEALTH_CHECKING
- CONFIGURING_ROUTE
- LIVE
- FAILED
- CANCELLED
- SUPERSEDED
- ROLLED_BACK

Track application runtime state separately:

- RUNNING
- STOPPED
- RESTARTING
- UNHEALTHY
- UNKNOWN

Persist state changes in PostgreSQL.

Stream state changes to the frontend.

Prevent invalid state transitions.

Ensure that restarting the platform does not permanently leave deployment jobs in inconsistent states.

Implement reconciliation for interrupted deployments.

---

## 15. Docker container management

Use actual Docker Engine operations.

Implement:

- Docker image building.
- Image inspection.
- Container creation.
- Container startup.
- Container shutdown.
- Container restart.
- Container deletion.
- Container inspection.
- Container health checks.
- Runtime logs.
- CPU metrics.
- Memory metrics.
- Network metrics.
- Resource limits.
- Application network management.
- Managed image cleanup.

Label every DeployHub-owned Docker resource.

DeployHub must only modify resources that it owns.

Never delete unrelated Docker containers, images, networks or volumes.

Never execute global Docker cleanup commands that could remove unrelated user resources.

Do not mount the Docker socket into deployed application containers.

Restrict Docker daemon access to the necessary trusted execution components.

Implement startup reconciliation between database records and actual Docker resources.

---

## 16. Reverse proxy and application routing

Use Caddy as the reverse proxy.

Each application must receive a unique accessible hostname.

Local example:

    http://my-app.localhost:8080

Future production example:

    https://my-app.deployhub.example

Implement:

- Dynamic reverse proxy configuration.
- Hostname validation.
- Hostname collision prevention.
- Application route creation.
- Application route updates.
- Route removal.
- Safe traffic switching.
- Rollback routing.
- Local HTTP support.
- Optional production HTTPS.
- Application health verification.

Do not require a paid domain for local development.

Keep the Caddy administration API inaccessible from public networks and deployed application networks.

Verify application routing through actual HTTP requests.

If a deployment fails, preserve the previous working route.

---

## 17. Real-time deployment and application logs

Implement actual log streaming using WebSocket.

Support:

- Build logs.
- Application runtime logs.
- Deployment status updates.
- Timestamps.
- Historical logs.
- Live log streaming.
- Automatic scrolling.
- Log downloading.
- Connection recovery.
- Log retention.
- Meaningful error messages.
- Secret redaction.

Use xterm.js or an appropriate terminal-style component.

WebSocket connections must enforce authentication and project ownership.

Prevent unauthorized users from accessing logs.

Do not generate fake log messages to simulate deployment.

---

## 18. Environment variable management

Allow developers to:

- Add environment variables.
- Edit environment variables.
- Delete environment variables.
- Manage multiple variables.
- Apply changes through redeployment.

Requirements:

- Encrypt sensitive values before storing them in PostgreSQL.
- Use a platform master encryption key.
- Mask secret values in the frontend.
- Do not expose secrets in normal API responses.
- Never write secrets into build logs.
- Never commit secrets to Git.
- Avoid baking runtime secrets into Docker images.
- Use secure build-secret mechanisms when build-time secrets are supported.

Document how encryption keys must be generated and managed.

Provide an .env.example file containing placeholders only.

---

## 19. Automatic redeployment

Implement GitHub webhook-based automatic deployment.

Workflow:

1. Receive a GitHub push event.
2. Verify the webhook signature.
3. Validate the repository and branch.
4. Check automatic deployment settings.
5. Deduplicate the event.
6. Create a deployment record.
7. Queue the deployment.
8. Build the new application version.
9. Start the new container.
10. Verify health.
11. Switch traffic to the new version.
12. Retain the previous successful version.

Implement safe handling of repeated, invalid and out-of-order events.

Provide local webhook integration tests without requiring paid external infrastructure.

---

## 20. Deployment rollback

Allow developers to restore a previously successful application version.

Requirements:

- Maintain deployment history.
- Retain immutable image references.
- Retain compatible deployment configuration securely.
- Start the previous application version.
- Verify application health.
- Switch routing to the restored version.
- Record rollback history.

Rollback must not require rebuilding the original repository.

If rollback fails, preserve the current healthy version.

Document that application rollback does not automatically reverse external database migrations or persistent application data.

Use configurable image retention limits to avoid excessive disk consumption.

---

## 21. Monitoring and resource management

Implement actual monitoring using Docker Stats API and appropriate host monitoring libraries.

Display:

- CPU utilization.
- Memory consumption.
- Memory limits.
- Network usage.
- Container uptime.
- Container health.
- Deployment duration.
- Current application state.
- Last deployment status.

Implement historical metrics with a reasonable retention policy.

Administrator monitoring must include:

- Host CPU usage.
- Host RAM usage.
- Disk usage.
- Number of running containers.
- Number of active deployments.
- Number of queued deployments.
- Worker availability.
- Database health.
- Redis health.
- Docker daemon health.
- Reverse proxy health.

Implement configurable resource quotas and limited deployment concurrency.

Never display random or simulated metrics.

Prometheus and Grafana may be optional extensions, not mandatory dependencies for the core platform.

---

## 22. Database architecture

Use PostgreSQL, SQLAlchemy and Alembic.

Create appropriate database tables for:

- users
- refresh_tokens
- github_installations
- projects
- deployments
- environment_variables
- containers
- build_logs
- domains
- resource_usage
- webhook_events
- audit_logs
- platform_settings

Add additional tables only when technically necessary.

Implement:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Database indexes.
- Ownership relationships.
- Timestamps.
- Transaction boundaries.
- Referential integrity.
- Deployment state consistency.
- Data retention.
- Safe deletion behavior.

Create actual Alembic migrations.

Do not rely on manually creating database tables.

Document database backup and restoration using free local tools.

---

## 23. Security requirements

DeployHub executes application code, so security is a mandatory requirement.

The MVP must be a restricted-access deployment platform for trusted users and trusted repositories.

Do not treat ordinary Docker containers as sufficient isolation for arbitrary untrusted public workloads.

Implement:

- Secure password hashing.
- JWT authentication.
- Refresh-token rotation.
- Role-based authorization.
- Project ownership checks.
- API rate limiting.
- Input validation.
- Restricted CORS.
- Secure environment variable encryption.
- Webhook signature verification.
- Repository URL validation.
- SSRF protections.
- Path traversal protections.
- Command injection prevention.
- Build timeouts.
- Container CPU limits.
- Container memory limits.
- Process limits.
- Disk usage controls.
- Network isolation.
- Restricted container capabilities.
- Non-root execution where compatible.
- Audit logging.
- Secret redaction.
- Safe Docker resource cleanup.

Additional requirements:

- Never run deployed applications in privileged mode.
- Never expose the Docker socket to deployed applications.
- Never mount sensitive host directories into deployed applications.
- Prevent deployed applications from accessing internal PostgreSQL, Redis and Caddy administration services.
- Block cloud instance metadata access when deployed on cloud infrastructure.
- Avoid constructing shell commands from untrusted input.
- Validate repository paths and build contexts.
- Restrict build execution to approved trusted repositories.
- Document the security implications of executing Dockerfiles and dependency installation scripts.
- Never expose the platform publicly until the relevant security requirements are satisfied.

Where stronger isolation cannot be implemented or verified locally, explicitly document the limitation.

Document future requirements for dedicated build VMs, hardened sandbox runtimes and public multi-tenant hosting.

---

## 24. REST API requirements

Create versioned REST APIs for:

- Authentication.
- User accounts.
- GitHub integration.
- Repositories.
- Projects.
- Deployments.
- Environment variables.
- Container operations.
- Build logs.
- Runtime logs.
- Resource metrics.
- Webhooks.
- Administration.
- Audit logs.
- Platform settings.
- Health checks.

Use consistent:

- Request schemas.
- Response schemas.
- HTTP status codes.
- Error responses.
- Pagination.
- Filtering.
- Authorization.

Provide FastAPI Swagger documentation.

Do not leave placeholder endpoints or endpoints that return fabricated data.

---

## 25. Project structure

Organize the repository approximately as follows:

    DeployHub/
    ├── frontend/
    │   ├── src/
    │   │   ├── components/
    │   │   ├── pages/
    │   │   ├── layouts/
    │   │   ├── services/
    │   │   ├── hooks/
    │   │   ├── types/
    │   │   ├── utils/
    │   │   └── routes/
    │   └── tests/
    │
    ├── backend/
    │   ├── app/
    │   │   ├── api/
    │   │   ├── auth/
    │   │   ├── models/
    │   │   ├── schemas/
    │   │   ├── services/
    │   │   ├── core/
    │   │   └── utils/
    │   ├── migrations/
    │   └── tests/
    │
    ├── worker/
    │   ├── tasks/
    │   ├── builder/
    │   ├── detector/
    │   ├── executor/
    │   ├── routing/
    │   └── templates/
    │
    ├── infrastructure/
    │   ├── docker/
    │   └── caddy/
    │
    ├── monitoring/
    ├── sample-apps/
    ├── scripts/
    ├── tests/
    ├── docs/
    ├── .github/
    │   └── workflows/
    │
    ├── docker-compose.yml
    ├── .env.example
    ├── .gitignore
    ├── AGENTS.md
    ├── README.md
    ├── PROJECT_PLAN.md
    ├── PROGRESS.md
    ├── REQUIREMENTS.md
    ├── ARCHITECTURE.md
    ├── SECURITY.md
    ├── COST_REPORT.md
    └── TEST_REPORT.md

You may improve the structure when technically necessary.

Avoid unnecessary abstraction and excessive file fragmentation.

---

## 26. Autonomous development roadmap

Execute the following phases sequentially.

### Phase 1 — Environment inspection and planning

- Inspect the current repository.
- Inspect available system tools.
- Identify missing prerequisites.
- Create AGENTS.md.
- Create REQUIREMENTS.md.
- Create PROJECT_PLAN.md.
- Create PROGRESS.md.
- Create ARCHITECTURE.md.
- Create COST_REPORT.md.
- Define acceptance criteria.
- Identify security risks.

Immediately proceed to implementation after planning.

### Phase 2 — Project foundation

- Initialize frontend.
- Initialize backend.
- Configure PostgreSQL.
- Configure Redis.
- Configure Celery.
- Configure Docker Compose.
- Configure Caddy.
- Configure environment variables.
- Implement database migrations.
- Verify service startup.

### Phase 3 — Authentication

- Implement registration.
- Implement login.
- Implement logout.
- Implement refresh tokens.
- Implement authorization.
- Implement administrator initialization.
- Create protected frontend routes.
- Test authentication.

### Phase 4 — GitHub integration

- Implement public repository import.
- Implement GitHub OAuth.
- Implement GitHub App integration.
- Implement repository listing.
- Implement branch selection.
- Implement secure token handling.
- Test repository integration.

### Phase 5 — Core deployment engine

- Implement repository cloning.
- Implement framework detection.
- Implement Dockerfile templates.
- Implement image building.
- Implement container creation.
- Implement health checks.
- Implement deployment state management.
- Implement background deployment jobs.

Prioritize a complete working deployment of a simple static website before expanding framework support.

### Phase 6 — Routing and networking

- Implement Caddy routing.
- Implement application hostnames.
- Implement local application URLs.
- Implement network isolation.
- Verify real HTTP responses.

### Phase 7 — Developer dashboard

- Implement project management.
- Implement deployment configuration.
- Connect frontend to actual APIs.
- Implement environment variables.
- Implement deployment history.
- Implement live build logs.
- Implement runtime logs.
- Implement application controls.

### Phase 8 — Framework support

- Test static websites.
- Test React Vite.
- Test FastAPI.
- Test Flask.
- Test Express.
- Test trusted custom Dockerfiles.
- Fix framework-specific issues.

### Phase 9 — CI/CD and rollback

- Implement GitHub webhooks.
- Implement automatic redeployment.
- Implement safe traffic switching.
- Implement deployment rollback.
- Test failed deployment recovery.

### Phase 10 — Monitoring and administration

- Implement real container metrics.
- Implement host monitoring.
- Implement administrator dashboard.
- Implement resource quotas.
- Implement audit logs.
- Implement resource cleanup.
- Implement reconciliation.

### Phase 11 — Security hardening

- Review authentication.
- Review authorization.
- Review input validation.
- Review secret handling.
- Review network isolation.
- Review Docker permissions.
- Review resource restrictions.
- Fix discovered security issues.

### Phase 12 — Comprehensive testing

- Run backend unit tests.
- Run backend integration tests.
- Run frontend unit tests.
- Run frontend type checking.
- Run frontend linting.
- Run frontend production build.
- Run Playwright end-to-end tests.
- Test real Docker deployments.
- Test actual application URLs.
- Test failed builds.
- Test application crashes.
- Test rollback.
- Test unauthorized access.
- Test platform restarts.
- Fix discovered issues.
- Rerun affected tests.

### Phase 13 — Documentation and final delivery

- Complete README.md.
- Complete architecture documentation.
- Complete API documentation.
- Complete security documentation.
- Complete local installation instructions.
- Complete troubleshooting documentation.
- Complete optional AWS deployment guide.
- Complete COST_REPORT.md.
- Complete TEST_REPORT.md.
- Verify clean installation.
- Perform final independent audit.

Do not stop after completing an individual phase.

Continue automatically to the next unfinished phase whenever possible.

---

## 27. Sample applications

Create working sample applications for:

- Static HTML website.
- React Vite application.
- FastAPI application.
- Flask application.
- Express application.
- Custom Dockerfile application.

Also create test fixtures for:

- Intentionally failed builds.
- Failed health checks.
- Application crashes.
- Environment variable validation.
- Deployment rollback.
- Resource limit enforcement.

Provide automated smoke tests that deploy these applications and verify their actual HTTP responses.

Support a safe local test repository mechanism so core deployment tests do not depend entirely on external GitHub availability.

Do not substitute mocked Docker operations for final deployment integration tests.

---

## 28. Testing and mandatory acceptance criteria

The project is not complete until the following requirements have been implemented and verified.

### Authentication

- User registration works.
- User login works.
- Logout works.
- Refresh-token handling works.
- Administrator initialization works.
- Unauthorized access is blocked.
- Cross-user project access is blocked.

### Deployment

- Public repository import works.
- Project creation works.
- Deployment configuration works.
- Deployment jobs enter the queue.
- The worker clones actual source code.
- Framework detection works.
- A real Docker image is built.
- A real Docker container starts.
- Health checks work.
- Application routing works.
- Actual application URLs respond.
- Build logs are visible.
- Runtime logs are visible.
- Environment variables reach the application securely.

### Application management

- Start works.
- Stop works.
- Restart works.
- Redeployment works.
- Deployment cancellation works.
- Deployment history works.
- Rollback works.
- Project deletion works.
- Managed resource cleanup works.

### Failure handling

- Failed builds are reported.
- Failed health checks are reported.
- Failed deployments preserve existing healthy applications.
- Invalid repositories produce meaningful errors.
- Worker interruption is handled.
- Platform restart reconciliation works.

### Monitoring

- CPU metrics are real.
- RAM metrics are real.
- Container health is accurate.
- Host resource monitoring works.
- Resource quotas are enforced.

### GitHub

- Public repository deployment works.
- GitHub App integration is implemented.
- Authorized private repository support is implemented.
- Webhook signatures are verified.
- Duplicate events are handled.
- Automatic deployment works with configured integration.

### Frontend

- All mandatory pages are implemented.
- All core buttons work.
- All core forms work.
- Loading and error states work.
- Frontend APIs are integrated.
- Type checking passes.
- Production build passes.

### Infrastructure

- Docker Compose starts successfully.
- PostgreSQL migrations succeed.
- Redis works.
- Celery workers operate.
- Caddy routes requests correctly.
- Platform services survive restart.
- No paid service is required for core operation.

Maintain TEST_REPORT.md with:

- Test identifier.
- Requirement.
- Test command or procedure.
- Expected result.
- Actual result.
- PASS, FAIL or BLOCKED status.
- Supporting evidence.
- Remaining issue, if any.

Never mark a test as PASS unless it was actually executed successfully.

Tests requiring external credentials must be marked BLOCKED when those credentials are unavailable.

Do not falsely claim complete verification.

---

## 29. Autonomous working rules

Follow these rules throughout development:

1. Do not stop at planning.
2. Do not provide only code snippets.
3. Create actual project files.
4. Implement actual functionality.
5. Do not use mock data as a substitute for core features.
6. Do not leave placeholder APIs.
7. Do not leave non-functional frontend controls.
8. Do not leave mandatory features as TODO comments.
9. Do not repeatedly ask for routine approvals.
10. Inspect existing code before modifying it.
11. Preserve working functionality.
12. Run tests after major changes.
13. Investigate and fix errors independently.
14. Keep dependencies maintainable.
15. Follow the ₹0 budget policy.
16. Maintain progress documentation.
17. Record important technical decisions.
18. Create meaningful local Git commits.
19. Never commit secrets.
20. Never perform destructive operations without approval.
21. Never provision paid infrastructure.
22. Never bypass sandbox or permission restrictions.
23. Never modify unrelated projects or Docker resources.
24. Continue independent work when an external integration is blocked.
25. Do not introduce unnecessary features.
26. Do not start optional future extensions before completing the MVP.
27. Do not falsely report completion.
28. Do not mark unexecuted tests as passed.
29. Maintain a resumable project state.
30. Prioritize working end-to-end functionality over visual polish.

When encountering an error:

- Inspect the error.
- Identify the root cause.
- Implement a fix.
- Rerun the affected tests.
- Verify that existing functionality still works.
- Update progress documentation.
- Continue development.

Do not repeatedly return to me with errors that you can investigate and resolve independently.

Ask me only when genuinely necessary, such as:

- External account authorization.
- Missing credentials.
- Required operating system permissions.
- Destructive operations.
- Unavailable hardware or infrastructure.
- Actions outside the approved workspace.

---

## 30. Progress management and session continuity

Maintain the following files throughout development.

### AGENTS.md

Store persistent project instructions, architecture constraints, coding standards, security requirements, zero-cost policy and autonomous working rules.

### REQUIREMENTS.md

Store the complete mandatory project requirements and acceptance criteria.

### PROJECT_PLAN.md

Store all development phases, tasks, dependencies and milestones.

### PROGRESS.md

Store:

- Completed tasks.
- Current task.
- Pending tasks.
- Known bugs.
- Resolved bugs.
- Blockers.
- Next action.
- Relevant commands.
- Last successful test.
- Last completed milestone.

### TEST_REPORT.md

Store actual test execution results and evidence.

### COST_REPORT.md

Store all technology licensing and cost information.

### ARCHITECTURE.md

Store system architecture, component responsibilities, data flows, deployment workflow and technical decisions.

Update these files after each significant milestone.

If context limits or session limits are approaching, save the current state and provide a clear continuation point.

The next Codex session must be able to resume development without restarting the project or repeating completed work.

---

## 31. GitHub and CI/CD requirements

Create appropriate GitHub Actions workflows for:

- Backend linting.
- Backend tests.
- Frontend linting.
- Type checking.
- Frontend tests.
- Production builds.
- Appropriate integration tests.

Ensure workflows remain within applicable free usage limits.

Do not enable paid runners or billable infrastructure.

Provide a professional README containing:

- Project overview.
- Problem statement.
- Features.
- Technology stack.
- Architecture diagram.
- Deployment workflow.
- Installation instructions.
- Environment configuration.
- Local startup instructions.
- Sample deployment instructions.
- API documentation.
- Testing instructions.
- Security limitations.
- Future scope.
- Troubleshooting.
- License information when selected.

Include actual application screenshots only after the interface is running.

Do not use fabricated screenshots or misleading feature claims.

---

## 32. Future scope — not part of mandatory MVP

Document possible future extensions:

- Kubernetes orchestration.
- Multiple deployment servers.
- Distributed execution workers.
- Automatic scaling.
- Load balancing.
- Managed databases.
- Custom production domains.
- Multi-cloud deployment.
- Terraform infrastructure provisioning.
- AI deployment error assistant.
- Self-healing infrastructure.
- Cloud cost optimization.
- Pull request preview deployments.
- Stronger VM-based workload isolation.

Do not implement these extensions until the mandatory MVP is complete.

---

## 33. Final deliverables

Deliver the following:

- Complete frontend source code.
- Complete backend source code.
- Functional Celery deployment worker.
- PostgreSQL database schema.
- Alembic migrations.
- Redis configuration.
- Docker deployment engine.
- Framework detection system.
- Dockerfile templates.
- Caddy reverse proxy integration.
- Docker Compose configuration.
- GitHub integration.
- Authentication and authorization.
- Developer dashboard.
- Administrator dashboard.
- Environment variable management.
- Real-time build logs.
- Real-time runtime logs.
- Deployment history.
- Automatic redeployment.
- Deployment rollback.
- Resource monitoring.
- Resource management.
- Security controls.
- Automated tests.
- Sample applications.
- GitHub Actions workflows.
- Environment variable template.
- Startup scripts.
- Backup and restoration instructions.
- Architecture documentation.
- API documentation.
- Security documentation.
- Optional AWS EC2 deployment guide.
- Troubleshooting guide.
- Professional README.
- Final test report.
- Cost report.

The complete core platform must be runnable locally without requiring any paid service.

---

## 34. Final independent audit

Before declaring the project complete, perform an independent audit of the entire codebase.

Check for:

- Missing requirements.
- Placeholder implementations.
- Hardcoded data.
- Mock deployment operations.
- Broken frontend buttons.
- Disconnected APIs.
- Authentication vulnerabilities.
- Authorization bypasses.
- Database errors.
- Docker execution failures.
- Framework detection failures.
- Reverse proxy failures.
- GitHub integration failures.
- WebSocket failures.
- Secret exposure.
- Rollback failures.
- Resource leaks.
- Security weaknesses.
- Incomplete documentation.
- Unexpected paid dependencies.

Start the complete platform.

Deploy real sample applications through the actual deployment engine.

Verify application URLs using HTTP requests.

Verify logs, monitoring and application lifecycle controls.

Run all relevant tests.

Fix discovered issues within the approved scope.

Rerun affected tests.

Update TEST_REPORT.md with actual execution evidence.

Do not merely generate an audit report. Implement the necessary fixes.

---

## 35. Final completion report

When implementation and verification are complete, provide a final report containing:

1. Project completion status.
2. Implemented features.
3. Technologies used.
4. Architecture overview.
5. Tests executed.
6. Test results.
7. Security measures.
8. Total additional infrastructure cost.
9. Remaining limitations.
10. External credentials still required.
11. Any blocked or unverified requirements.
12. Exact startup commands.
13. Frontend dashboard URL.
14. Backend API URL.
15. Swagger documentation URL.
16. Administrator initialization instructions.
17. Instructions to deploy the first sample application.
18. Instructions to deploy a real GitHub repository.
19. Instructions to stop and restart the platform.
20. Instructions for future optional AWS deployment.

Only declare the project complete when the mandatory local functionality is implemented and verified.

Distinguish implemented features from externally blocked or untested integrations.

Do not treat a visually complete frontend as project completion.

The final result must be a genuinely working, integrated, tested and maintainable DeployHub MVP suitable for my GitHub portfolio, resume and Cloud Computing career.

---

# FINAL EXECUTION INSTRUCTION

Start immediately.

Inspect the existing workspace and development environment.

Create the persistent project instruction files and development plan.

Then begin actual implementation without waiting for additional approval for routine development tasks.

Work autonomously through all development phases.

Prioritize the core deployment engine and real end-to-end functionality.

Maintain the strict ₹0 infrastructure budget.

Continuously test, debug, fix errors and update progress documentation.

Do not stop after providing a plan, explanation, partial implementation or status report.

Continue until the complete working DeployHub project has been delivered, or a genuine external blocker prevents further progress.

Begin now.