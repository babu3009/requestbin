# PostgreSQL quick start

Run RequestBin locally with PostgreSQL, so that bins and accounts survive a restart. To use Docker instead, see the [Docker quick start](DOCKER_QUICK_START.md).

You need PostgreSQL and the Python setup from the [README](../README.md#quick-start).

1. **Create a user and database:**

   ```bash
   psql -U postgres
   ```

   ```sql
   CREATE USER requestbin WITH PASSWORD '<password>';
   CREATE DATABASE requestbin OWNER requestbin;
   ```

2. **Copy the settings file:**

   ```bash
   cp .env.sample .env
   ```

3. **Edit `.env`.** Set `POSTGRES_PASSWORD` to the password above, then set `ADMIN_EMAIL`, `ADMIN_PASSWORD` and `FLASK_SESSION_SECRET_KEY`.

4. **Start the app:**

   ```bash
   python web.py
   ```

It creates the tables and admin account. Open <http://localhost:3200> and log in.

If something fails, see [Troubleshooting](POSTGRESQL_SETUP.md#troubleshooting).
