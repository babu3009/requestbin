# Password management

Passwords must have at least 8 characters.

## Change your password

Log in and open `/auth/change-password`. Enter your current password, then the new one twice.

## Reset a forgotten password

1. On the login page, choose the forgotten password link, or open `/auth/forgot-password`.
2. Enter your email address. If an account exists, a code is sent to it.
3. Enter the code and your new password.

See [Email codes](OTP_VERIFICATION.md) if the code does not arrive.

## Admin passwords

Admins change their password the same way. Changing `ADMIN_PASSWORD` in the settings does not affect an account that already exists in PostgreSQL.

If an admin cannot log in or receive email, set the password in the database. Set the [connection variables](POSTGRESQL_SETUP.md#scripts), then run:

```bash
python scripts/admin/change_password.py
```

## After a leak

Changing a password does not end sessions that are already logged in. To end all sessions, also change `FLASK_SESSION_SECRET_KEY` and restart the app. This logs everyone out and makes existing private bins unviewable.
