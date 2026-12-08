# PostgreSQL scripts and troubleshooting

The app creates its own tables and admin account, so you normally need none of these scripts. Use them if the app's database user is not allowed to create tables, or to reset the admin account.

## Scripts

The Python scripts do not read `.env`. Set the connection first:

```bash
export POSTGRES_HOST=localhost POSTGRES_PORT=5432 POSTGRES_DB=requestbin
export POSTGRES_USER=requestbin POSTGRES_PASSWORD='<password>'
```

```powershell
$env:POSTGRES_HOST = "localhost"; $env:POSTGRES_PORT = "5432"; $env:POSTGRES_DB = "requestbin"
$env:POSTGRES_USER = "requestbin"; $env:POSTGRES_PASSWORD = "<password>"
```

### Create the tables

With `psql`, from the project folder:

```bash
psql -h localhost -U requestbin -d requestbin -f scripts/database/schema.sql
```

Or with Python, which also creates the admin account. **If that account exists, its password is reset.** The password is printed on screen.

```bash
export ADMIN_EMAIL='<email>' ADMIN_PASSWORD='<password>'
cd scripts/database
python init_postgres_schema.py
```

Run it from `scripts/database`, because it looks for `schema.sql` in the current folder.

### Change a password

```bash
python scripts/admin/change_password.py
```

It asks for the email address and new password, and shows the password as you type.

## Troubleshooting

| Error | What to do |
|---|---|
| `could not connect to server` or `connection refused` | Check that PostgreSQL is running with `pg_isready -h localhost -p 5432`. If you use a tunnel to a remote database, check that it is open |
| `password authentication failed` | Check `POSTGRES_USER` and `POSTGRES_PASSWORD`. Variables in your shell override `.env` |
| `database "requestbin" does not exist` | Create it. See the [quick start](POSTGRESQL_QUICKSTART.md) |
| `permission denied` | Grant access. See [Schema](POSTGRES_SCHEMA.md#permissions) |
| `relation "users" does not exist` | `POSTGRES_SCHEMA` is wrong, or the tables have not been created |
