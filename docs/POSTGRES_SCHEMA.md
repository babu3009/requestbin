# PostgreSQL schema

All tables are in one schema, `requestbin_app` by default. To use another name, set `POSTGRES_SCHEMA`. The app creates the schema and tables if they are missing.

## Tables

### `users`

| Column | Type | Purpose |
|---|---|---|
| `email` | `VARCHAR(255)` | Primary key |
| `password_hash` | `TEXT` | Hashed password |
| `is_admin` | `BOOLEAN` | Can manage users |
| `is_approved` | `BOOLEAN` | Can log in and create bins |
| `email_verified` | `BOOLEAN` | Has entered an emailed code |
| `otp_code` | `VARCHAR(6)` | Current code |
| `otp_created_at` | `TIMESTAMP` | When the code was created |
| `created_at`, `updated_at` | `TIMESTAMP` | |

### `bins`

| Column | Type | Purpose |
|---|---|---|
| `name` | `VARCHAR(255)` | Primary key, used in the URL |
| `created_at`, `expires_at` | `TIMESTAMP` | |
| `private` | `BOOLEAN` | Viewable only by the creating browser |
| `secret_key` | `BYTEA` | Identifies that browser |
| `color_r`, `color_g`, `color_b` | `INTEGER` | Bin color |
| `favicon_uri` | `TEXT` | Bin icon |
| `request_count` | `INTEGER` | Requests ever received |
| `owner_email` | `VARCHAR(255)` | The creator; set to null if that user is deleted |

### `requests`

| Column | Type | Purpose |
|---|---|---|
| `id` | `SERIAL` | Primary key; higher is newer |
| `bin_name` | `VARCHAR(255)` | The bin; its requests are deleted with it |
| `request_data` | `BYTEA` | The captured request, as a Python pickle |
| `created_at` | `TIMESTAMP` | |
| `request_order` | `INTEGER` | Not used for sorting |

### `stats`

Counters by `key` and `value`. The app uses `total_requests`.

## Created only by `schema.sql`

Running [schema.sql](../scripts/database/schema.sql) also adds extra indexes, a `bin_stats` view and a `cleanup_expired_bins()` function. The app does not need them. The file always uses the name `requestbin_app`.

## Permissions

If the app's user owns the database, it needs nothing more. Otherwise, an administrator can create the tables with `schema.sql` and grant access:

```sql
GRANT USAGE, CREATE ON SCHEMA requestbin_app TO <user>;
GRANT ALL ON ALL TABLES IN SCHEMA requestbin_app TO <user>;
GRANT ALL ON ALL SEQUENCES IN SCHEMA requestbin_app TO <user>;
```
