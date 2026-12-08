# Authentication code

For how authentication behaves, see [Authentication](AUTHENTICATION.md).

| File | Contents |
|---|---|
| [requestbin/auth/models.py](../requestbin/auth/models.py) | `User`: passwords, codes and approval rules |
| [requestbin/auth/storage.py](../requestbin/auth/storage.py) | Saving users in PostgreSQL or memory |
| [requestbin/auth/forms.py](../requestbin/auth/forms.py) | Forms and validation |
| [requestbin/auth/utils.py](../requestbin/auth/utils.py) | Emails |
| [requestbin/views/auth.py](../requestbin/views/auth.py) | Pages, and limits on wrong codes |
| [requestbin/templates/auth/](../requestbin/templates/auth/) | HTML |
| [requestbin/\_\_init\_\_.py](../requestbin/__init__.py) | URLs, Flask-Login and cookie settings |

## Pages

| URL | Purpose | Access |
|---|---|---|
| `/register` | Create an account | Anyone |
| `/verify-email`, `/resend-otp` | Verify the email address | After registering |
| `/login`, `/logout` | | Anyone |
| `/auth/forgot-password`, `/auth/reset-password`, `/auth/resend-reset-otp` | Reset a forgotten password | Logged out |
| `/auth/change-password` | Change password | Logged in |
| `/profile` | Account details | Logged in |
| `/admin/users` | Manage users | Admins |
| `/admin/approve/<email>`, `/admin/reject/<email>` | Approve or delete a user (POST) | Admins |

## Notes for developers

- Flask-Login uses the email address as the user's ID.
- `admin_required` and `approved_required` in `views/auth.py` restrict pages.
- Wrong-code counts are kept in memory, so they reset on restart and are not shared between instances.
- Tests are in `test_auth.py`, `test_auto_approve.py`, `test_otp.py` and `test_regressions.py`.
