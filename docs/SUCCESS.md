# First-run check

Use this list to confirm that a new installation or deployment works.

1. **Open the home page.** It loads without errors.
2. **Log in as admin.** Use the `ADMIN_EMAIL` and `ADMIN_PASSWORD` you set.
3. **Create a bin.** You see "Your bin is ready".
4. **Select "Send a test request".** The inspector opens with one request.
5. **Send another from a terminal.** It appears without reloading the page:

   ```bash
   curl -X POST -d "fizz=buzz" <bin-url>
   ```

6. **Register a second account.** The code arrives by email, or in the log if email is not set up.
7. **Restart the app.** With PostgreSQL, the bin and both accounts are still there. With Redis, the bin is still there.

On a live system, also check that the log has no `FLASK_SESSION_SECRET_KEY is not set` warning.

If a step fails, see [Troubleshooting](QUICKSTART.md#troubleshooting).
