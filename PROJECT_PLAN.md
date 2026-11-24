# Deployment milestones

1. Preserve and validate the existing implementation, migrations, sample applications and frontend.
2. Verify the developer workflow in a browser and document repeatable startup and testing.
3. On a Docker Engine host, build the stack and deploy each sample. Exercise failed builds, failed health checks, cancellation, restart, retained images, rollback and cleanup. Verify the previous application URL stays healthy after a failed replacement.
4. Verify GitHub App permissions, OAuth callbacks, revocation and signed push delivery using an authorized installation. Audit the requirements and document remaining gaps before a completion release.

The startup guide and static deployment smoke test are available. Repeat the Chromium scenario in a browser-capable environment. Run the static smoke test before validating the remaining framework and rollback cases.
