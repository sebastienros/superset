# Superset Aspire Python AppHost status

## Files in this PR

- `aspire/apphost.py`: Python AppHost that mirrors the strongest validated Superset harness.
- `aspire/aspire.config.json`: Python AppHost configuration with the Python polyglot feature enabled.
- `aspire/apphost.run.json`: local dashboard/resource service profile settings for the AppHost.
- `aspire/pylock.apphost.toml` and `aspire/apphost_requirements.txt`: Python AppHost dependency manifests.
- `aspire/pyproject.toml`: local Python project file so `uv run` does not inherit the Superset repo root dependencies.
- `aspire/aspire-compose-light.sh`: executable resource wrapper that launches the local-source Docker Compose workflow under Aspire.
- `aspire/docker-compose-aspire-local.yml`: compose file containing only the Superset app/init services, with PostgreSQL provided by Aspire.

## Resources created by the AppHost

- `superset-db`: Aspire-managed PostgreSQL server.
- `superset`: Aspire-managed PostgreSQL database for Superset metadata and examples.
- `superset-admin-password`: generated secret parameter for the admin account bootstrap.
- `superset-postgres-password`: generated secret parameter for PostgreSQL.
- `superset-secret-key`: generated secret parameter for `SUPERSET_SECRET_KEY`.
- `superset-database-host`: non-secret parameter set to `host.docker.internal` so compose-managed containers can reach the host-published PostgreSQL endpoint.
- `superset-database-user`: non-secret parameter set to `superset`.
- `superset-compose`: executable resource that runs the Superset init/app containers from the local source tree and exposes the backend on port `8088`.

## What was achieved

- Built and validated the same harness shape end-to-end in a temporary workspace before checking it in here.
- Kept Superset on its documented local-source compose workflow instead of replacing the app with prebuilt containers.
- Moved PostgreSQL into Aspire-managed infrastructure.
- Replaced hard-coded admin password, PostgreSQL password, and `SUPERSET_SECRET_KEY` values with generated Aspire parameters.
- Supplied `SUPERSET__SQLALCHEMY_DATABASE_URI` and `SUPERSET__SQLALCHEMY_EXAMPLES_URI` from the Aspire PostgreSQL database resource instead of hard-coded URLs.
- Verified the corresponding harness serves the backend successfully at `http://localhost:8088`, with `GET /health` returning `OK` and `GET /login/` returning `200`.
- Verified that the checked-in Python AppHost is discoverable enough for `aspire restore` to generate `.modules` and create a Python virtual environment from the `aspire/` folder.

## Remaining limitations

1. **Python API surface blocker:** the Python AppHost can be restored, but it still cannot be started with the required harness shape because `ExecutableResource` in the current Python polyglot surface does not expose `with_environment(...)`.
   - Running `aspire restore` from `aspire/` succeeds and generates `.modules`.
   - Running `aspire start` from `aspire/` then fails inside `apphost.py` with:
     - `AttributeError: 'ExecutableResource' object has no attribute 'with_environment'`
   - This blocks the exact capability the harness needs to satisfy the hard requirements: injecting Aspire-generated secrets and the Aspire-derived PostgreSQL connection strings into the compose wrapper without hard-coding them.
2. **Superset telemetry gap:** the Superset repo does not appear to expose usable OTLP exporter or OpenTelemetry application instrumentation beyond the `opentelemetry-api` dependency declaration in `requirements/development.txt`.
3. **Optional frontend dev container:** the upstream `superset-node-light` container is still not part of this harness. It was not required for the validated backend workflow and currently fails upstream during `npm` install with an `@swc/core` `node postinstall.js` bus error.

## Most important blocker

The current blocker is **missing Python `ExecutableResource.with_environment(...)` support**, not the Superset app model itself. The equivalent harness has already been proven with a TypeScript AppHost; this PR captures the same orchestration as a Python AppHost so it is ready once the Python executable-resource environment API catches up.
