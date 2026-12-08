# Configuration reference

RequestBin reads its settings from environment variables. For local runs you can put them in a `.env` file in the project folder:

```bash
cp .env.sample .env
```

Variables set in the environment override `.env`. Never commit `.env`; git ignores it. Use different passwords and keys for local and live systems.

## Core

| Variable | Default | Purpose |
|---|---|---|
| `REALM` | `local` | Set to `prod` on live systems. Any other value turns on debug mode, which is unsafe on a public server |
| `PORT` | `3200` | Port to listen on. The Docker image uses `8000` |
| `FLASK_SESSION_SECRET_KEY` | A public built-in key | Signs login sessions. **Always set this on live systems** |
| `STORAGE_BACKEND` | `memory` | `memory`, `redis` or `postgresql`, or a full class path |

Generate a session key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Changing the key logs everyone out and makes existing private bins unviewable.

## Bins

| Variable | Default | Purpose |
|---|---|---|
| `MAX_REQUESTS` | `100` | Requests kept per bin; the sample files use `200` |
| `BIN_TTL` | `345600` (96 hours) | How long a bin lasts, in seconds |
| `MAX_RAW_SIZE` | `10240` | Characters of the raw body shown per request |

## Accounts

| Variable | Default | Purpose |
|---|---|---|
| `ADMIN_EMAIL` | `admin@requestbin.local` | Admin account, created at startup if it does not exist |
| `ADMIN_PASSWORD` | `admin123` | Password for a newly created admin account |
| `AUTO_APPROVE_DOMAINS` | `tarento.com,ivolve.ai` | Email domains that skip admin approval, separated by commas |

With PostgreSQL, changing `ADMIN_PASSWORD` later does not change an existing admin's password. See [Password management](PASSWORD_MANAGEMENT.md).

## Email

| Variable | Default | Purpose |
|---|---|---|
| `SMTP_HOST` | None | Mail server |
| `SMTP_PORT` | `587` | Mail server port |
| `SMTP_USER` | None | User name |
| `SMTP_PASSWORD` | None | Password |
| `SMTP_USE_TLS` | `true` | Use TLS |
| `SMTP_FROM_EMAIL` | `SMTP_USER` | Sender address |

Without a host, user and password, codes are written to the app's log instead of emailed.

## PostgreSQL

| Variable | Default |
|---|---|
| `POSTGRES_HOST` | `localhost` |
| `POSTGRES_PORT` | `5432` |
| `POSTGRES_DB` | `requestbin` |
| `POSTGRES_USER` | `postgres` |
| `POSTGRES_PASSWORD` | Empty |
| `POSTGRES_SCHEMA` | `requestbin_app` |
| `POSTGRES_SSLMODE` | `prefer` |

On Cloud Foundry, connection details come from the bound service instead.

## Redis

| Variable | Example |
|---|---|
| `REDIS_URL` | `redis://localhost:6379`, or `rediss://` for TLS |

On Cloud Foundry, connection details come from the bound service instead.

## Cross-origin requests

| Variable | Default | Purpose |
|---|---|---|
| `ENABLE_CORS` | Off | Set to `true` to add CORS headers to all pages |
| `CORS_ORIGINS` | `*` | Allowed origins when CORS is on |
