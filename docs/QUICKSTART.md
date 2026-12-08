# Quick start and troubleshooting

## Run locally

Follow the [README quick start](../README.md#quick-start) to run with memory storage. To keep data between restarts, use [PostgreSQL](POSTGRESQL_QUICKSTART.md).

The app runs at <http://localhost:3200>. Without other settings, log in as `admin@requestbin.local` with password `admin123`.

## Troubleshooting

To check the settings, storage and admin account, run:

```bash
python scripts/debug/diagnose.py
```

It creates one test bin in the configured storage.

### "Bin Not found"

- The bin has expired. Bins last 96 hours by default.
- The app was restarted while using memory storage.
- The app is using a different database or backend from the one the bin was created in. Check `STORAGE_BACKEND`.

### "Private bin"

A private bin opens only in the browser that created it. Clearing cookies, logging in from another browser, or changing `FLASK_SESSION_SECRET_KEY` makes it unviewable.

### Cannot log in

- **Account pending approval:** an admin must approve it at `/admin/users`.
- **Email not verified:** enter the emailed code. If email is not set up, the code is in the app's log.
- **Account missing after a restart:** accounts are kept only in memory unless you use PostgreSQL.
- **Admin password from the settings does not work:** it applies only when the account is first created. See [Password management](PASSWORD_MANAGEMENT.md).

### `ModuleNotFoundError`

Activate your virtual environment and run `pip install -r requirements.txt`.

### The inspector says "Reconnecting"

The browser cannot open the live connection. Check that a proxy or firewall allows WebSockets and that the browser can load scripts from `cdn.socket.io`. You can still use the refresh button.

### Port already in use

Choose another one with the `PORT` variable.

### Database connection fails

See [PostgreSQL troubleshooting](POSTGRESQL_SETUP.md#troubleshooting).
