# Docker deployment

To get started, follow the [Docker quick start](DOCKER_QUICK_START.md).

## Choose a backend

| | PostgreSQL | Redis |
|---|---|---|
| Bins and requests survive a restart | Yes | Yes |
| User accounts survive a restart | Yes | No |
| Settings file | `.env.postgresql.sample` | `.env.redis.sample` |

Without a `.env` file, Compose uses Redis and default passwords.

## Switch backends

```bash
./scripts/deployment/switch-backend.sh postgresql       # or redis, or status
docker compose up -d
```

```powershell
.\scripts\deployment\switch-backend.ps1 postgresql      # or redis, or status
docker compose up -d
```

The script saves your current `.env` as `.env.backup`, then replaces it with `.env.postgresql` or `.env.redis` if you have one, or otherwise with the sample. **Check the passwords in the new `.env` before starting.** Data is not moved between backends.

## Email

Compose does not pass email settings to the app, so codes appear in its log:

```bash
docker compose logs app
```

To send email, add the settings under `environment` for the `app` service in `docker-compose.yml`:

```yaml
      SMTP_HOST: ${SMTP_HOST:-}
      SMTP_PORT: ${SMTP_PORT:-587}
      SMTP_USER: ${SMTP_USER:-}
      SMTP_PASSWORD: ${SMTP_PASSWORD:-}
      SMTP_FROM_EMAIL: ${SMTP_FROM_EMAIL:-}
```

## Run without Compose

```bash
docker build -t requestbin .
docker run -d -p 8000:8000 \
  -e FLASK_SESSION_SECRET_KEY=<key> \
  -e ADMIN_EMAIL=<email> \
  -e ADMIN_PASSWORD=<password> \
  requestbin
```

This uses memory storage. To keep data, add the PostgreSQL variables from the [configuration reference](CONFIG_UPDATE.md).

## Back up PostgreSQL

If you changed the database user or name, use yours in place of `requestbin`.

```bash
docker compose exec -T postgres pg_dump -U requestbin requestbin > backup.sql
```

To restore into an empty database:

```bash
docker compose stop app
docker compose exec -T postgres psql -U requestbin requestbin < backup.sql
docker compose start app
```

Compose creates the tables in a new database, so drop the `requestbin_app` schema before restoring into one.

## Before going live

- Set strong values for `FLASK_SESSION_SECRET_KEY`, `ADMIN_PASSWORD` and `POSTGRES_PASSWORD`.
- Put an HTTPS proxy that supports WebSockets in front of port 8000.
- Run one app container.

## Troubleshooting

| Problem | What to do |
|---|---|
| Port 8000 is in use | In `docker-compose.yml`, change `"8000:8000"` to, for example, `"8080:8000"` |
| PostgreSQL refuses the password | The password is set when the database volume is first created. Use the original, or delete the volume **and its data** with `docker compose down -v` |
| Changes to `.env` have no effect | Run `docker compose up -d`, not `restart` |
| The app does not start | Run `docker compose logs app` |
