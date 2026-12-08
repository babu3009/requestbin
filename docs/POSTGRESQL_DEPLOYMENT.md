# PostgreSQL operations

To set up PostgreSQL, see the [local quick start](POSTGRESQL_QUICKSTART.md), [SAP BTP deployment](SAP_BTP_DEPLOYMENT.md) or [Docker deployment](DOCKER_DEPLOYMENT.md).

These examples assume a database and user named `requestbin`.

## Connections

The app uses two pools, one for bins and one for accounts. Each opens up to 10 connections, so allow at least 20. Connections that the server has dropped are replaced automatically.

On Cloud Foundry the app takes its connection details from a bound `postgresql`, `postgresql-db` or `postgres` service. Elsewhere it uses the `POSTGRES_*` variables. Set `POSTGRES_SSLMODE=require` if the database is on another network.

## Backup and restore

```bash
pg_dump -h <host> -U requestbin -n requestbin_app requestbin > backup.sql
```

To restore, stop the app and load the backup into a database that has no `requestbin_app` schema:

```bash
psql -h <host> -U requestbin requestbin < backup.sql
```

Captured requests may contain personal data or credentials, so store backups securely.

## Cleanup

The app deletes expired bins, and their requests, whenever bins are opened or created. To do it by hand:

```sql
DELETE FROM requestbin_app.bins WHERE expires_at < NOW();
```

## Monitoring

```sql
SET search_path TO requestbin_app;

-- Bins with the most requests stored
SELECT bin_name, COUNT(*) FROM requests GROUP BY bin_name ORDER BY 2 DESC LIMIT 10;

-- Requests per hour over the last day
SELECT DATE_TRUNC('hour', created_at) AS hour, COUNT(*)
FROM requests
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY hour ORDER BY hour DESC;

-- Table sizes
SELECT relname, pg_size_pretty(pg_total_relation_size(relid))
FROM pg_statio_user_tables
WHERE schemaname = 'requestbin_app';
```

The request queries cover only stored requests; older ones are removed once a bin reaches `MAX_REQUESTS`.

## Moving from Redis

Data cannot be moved. Deploy with PostgreSQL and start with new bins and accounts.

## Security

- Only the app should be able to write to the database. Captured requests are stored as Python pickles, so anyone who can change them could run code in the app.
- Use a separate database user with a strong password.
