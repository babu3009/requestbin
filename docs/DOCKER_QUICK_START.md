# Docker quick start

You need Docker with Docker Compose. Run these commands from the project folder.

1. **Choose a backend and copy its settings.** PostgreSQL is recommended, because with Redis, user accounts are lost on restart.

   ```bash
   cp .env.postgresql.sample .env      # or .env.redis.sample
   ```

2. **Edit `.env`.** Change the passwords and set `FLASK_SESSION_SECRET_KEY`.

3. **Start:**

   ```bash
   docker compose up -d --build
   ```

4. Open <http://localhost:8000> and log in with the `ADMIN_EMAIL` and `ADMIN_PASSWORD` from `.env`.

## Common commands

| Task | Command |
|---|---|
| View logs | `docker compose logs -f app` |
| Apply changes to `.env` | `docker compose up -d` |
| Update after pulling code | `docker compose up -d --build` |
| Stop, keeping data | `docker compose down` |
| Stop and **delete all data** | `docker compose down -v` |

`docker compose restart` does not pick up changes to `.env`.

For more, see [Docker deployment](DOCKER_DEPLOYMENT.md).
