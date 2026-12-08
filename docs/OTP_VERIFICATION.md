# Email codes

RequestBin emails a 6-digit code (a one-time password, or OTP) to verify a new account or reset a password.

## How codes work

- A code lasts 24 hours and works once.
- After 5 wrong guesses it stops working, and the user must request a new one.
- Requesting a new code replaces the old one.
- Every new user needs a code. Admin accounts created at startup do not.

## Set up email

Set these variables, then restart the app:

```bash
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=<user>
SMTP_PASSWORD=<password>
SMTP_USE_TLS=true
SMTP_FROM_EMAIL=no-reply@example.com
```

With Docker Compose, also [pass them to the app](DOCKER_DEPLOYMENT.md#email).

Some providers require an app password instead of your normal one. For Gmail, use `smtp.gmail.com` and [create an app password](https://myaccount.google.com/apppasswords).

## Without email

If `SMTP_HOST`, `SMTP_USER` or `SMTP_PASSWORD` is missing, codes are written to the app's log. Use this for local development only: anyone who can read the log could reset any account's password.

## Troubleshooting

| Problem | What to do |
|---|---|
| "The code could not be sent" | Check the log for the mail server's error, then check the settings |
| No error, but no email | Check the spam folder, and check the log in case email is not set up. Password reset never reports a failure, so check its log entries too |
| "This code no longer works" | It has expired or had too many wrong guesses. Request a new one |
| Email cannot be fixed right now | With PostgreSQL, verify a user you trust in the database, as below |

```sql
UPDATE requestbin_app.users SET email_verified = TRUE WHERE email = '<email>';
```

If their domain is not approved automatically, an admin must still approve them.
