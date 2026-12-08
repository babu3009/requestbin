# Data retention

## What survives a restart

| Backend | Bins and requests | User accounts |
|---|---|---|
| Memory | Lost | Lost |
| Redis | Kept | **Lost**: accounts are held in memory |
| PostgreSQL | Kept | Kept |

Use PostgreSQL on any system where people register accounts. The default is memory.

## When data is deleted

- **Bins** expire 96 hours after they are created, along with their requests. New requests do not extend this. Change it with `BIN_TTL`.
- **Requests** are removed, oldest first, when a bin has more than `MAX_REQUESTS`.
- **Accounts** are kept until an admin removes them. With PostgreSQL, a removed user's bins stay until they expire.

Switching backends does not move data.

## Check which backend is in use

Look at `STORAGE_BACKEND` in your environment or `.env` file. If it is not set, the app uses memory.

If data disappears on restart although you expect PostgreSQL, check that a variable in your shell is not overriding `.env`.
