# Authentication

## What needs a login

| Action | Who can do it |
|---|---|
| Send a request to a bin | Anyone |
| Read a public bin through the API | Anyone who knows its name |
| Open the inspector for a public bin | Any logged-in user |
| Create a bin | Any logged-in, approved user |
| View a private bin | The browser that created it; the inspector also needs a login |
| Manage users | Admins |

## Registration

1. The user registers at `/register` with an email address and a password of at least 8 characters.
2. They receive a 6-digit code and enter it at `/verify-email`. See [Email codes](OTP_VERIFICATION.md).
3. If their email domain is in `AUTO_APPROVE_DOMAINS`, they can log in. Otherwise they wait for an admin, and are emailed once approved.

## Admin tasks

At `/admin/users`, admins can:

- **Approve** a user who has verified their email
- **Reject** a user, which deletes the account. Admin accounts cannot be deleted.

## The admin account

At startup, the app creates an admin with `ADMIN_EMAIL` and `ADMIN_PASSWORD` if that account does not exist. It needs no code or approval. On a live system, never use the default password.

There is no page for making another user an admin. With PostgreSQL, you can do it in the database:

```sql
UPDATE requestbin_app.users
SET is_admin = TRUE, is_approved = TRUE
WHERE email = '<email>';
```

## Security

- Passwords are stored as hashes.
- Codes stop working after 5 wrong guesses.
- Password reset does not reveal which accounts exist.
- Session cookies are not sent with form posts from other sites, and on Cloud Foundry they are sent only over HTTPS.
- Login redirects only to pages on the same site.

Set your own `FLASK_SESSION_SECRET_KEY` on live systems. The built-in key is public, so anyone could forge a login.

## Where accounts are stored

Only PostgreSQL keeps accounts. With memory or Redis storage, they are lost on restart.
