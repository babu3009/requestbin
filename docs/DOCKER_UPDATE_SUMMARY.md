# How the Docker setup works

## Image

The [Dockerfile](../Dockerfile) uses `python:3.14-slim`, sets `REALM=prod`, and runs `python web.py` on port 8000. It runs a single process, because live updates and in-memory data are not shared between processes.

`.env` is not copied into the image. Compose reads it and passes selected variables to the app.

## Compose services

| Service | Purpose | Data volume |
|---|---|---|
| `app` | RequestBin, on port 8000 | None |
| `redis` | Redis 7 | `redis-data` |
| `postgres` | PostgreSQL 15 | `postgres-data` |

Both databases always start; `STORAGE_BACKEND` decides which one the app uses. Neither is reachable from outside Docker.

PostgreSQL runs [schema.sql](../scripts/database/schema.sql) when its volume is first created.

## Automatic builds

The [GitHub workflow](../.github/workflows/docker.yml) builds the image for pull requests to `master`. For pushes to `master` and version tags, it also publishes the image to `kingster/requestbin` on Docker Hub, which needs that account's credentials in the repository secrets.
