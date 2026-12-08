# Deploy to SAP BTP Cloud Foundry

RequestBin runs on the Python buildpack with Python 3.14 and the `cflinuxfs5` stack. Use PostgreSQL: with Redis, user accounts are lost whenever the app restarts.

## Before you start

You need the [CF CLI](https://docs.cloudfoundry.org/cf-cli/install-go-cli.html) and access to a Cloud Foundry space.

```bash
cf login -a <api-endpoint> -o <org> -s <space>
```

## First deployment

1. **Create the database**, if you don't have one. Find the service and plan names with `cf marketplace`.

   ```bash
   cf create-service postgresql-db <plan> postgres
   cf service postgres        # wait for "create succeeded"
   ```

2. **Create your manifest:**

   ```bash
   cp config/manifest-postgresql.sample.yml config/manifest-postgresql.yml
   ```

3. **Fill in the manifest.** Replace every `<placeholder>`. Generate `FLASK_SESSION_SECRET_KEY` with:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Never commit this file; git ignores it.

4. **Deploy** from the project folder:

   ```bash
   cf push -f config/manifest-postgresql.yml -p .
   ```

The app finds the database through its service binding, then creates its tables and admin account. Work through the [first-run check](SUCCESS.md).

## Updating

```bash
cf push -f config/manifest-postgresql.yml -p . --strategy rolling
```

A rolling update keeps the app available. Keep `instances: 1`, because live updates are not shared between instances.

### Upgrading from a version before December 2026

- Set `FLASK_SESSION_SECRET_KEY` before you deploy.
- Everyone must log in again.
- Existing private bins can no longer be viewed.

## If credentials are exposed

1. Log in and change the admin password under **Change password**. Changing it in the manifest has no effect on an existing account.
2. Put a new `FLASK_SESSION_SECRET_KEY` in the manifest.
3. Replace the database credentials by rebinding the service, then deploy. The app is without its database between these commands, so choose a quiet time:

   ```bash
   cf unbind-service requestbin-app postgres
   cf bind-service requestbin-app postgres
   cf push -f config/manifest-postgresql.yml -p .
   ```

4. List any service keys with `cf service-keys postgres` and delete exposed ones with `cf delete-service-key postgres <key>`.

## Using Redis instead

Create a Redis service, copy `config/manifest.sample.yml` to `config/manifest.yml`, fill it in, and deploy with `-f config/manifest.yml`.

## Troubleshooting

```bash
cf app requestbin-app               # status, stack and buildpack
cf logs requestbin-app --recent     # recent log entries
cf services                         # service bindings
```

`cf env requestbin-app` also shows the settings, including passwords, so don't share its output.

| Problem | Likely cause |
|---|---|
| App does not start and the log shows a database error | The service is not bound, or its name in the manifest is wrong |
| Python version not found during staging | The landscape's buildpack does not offer 3.14. Check `cf buildpacks` |
| Everyone is logged out after a deployment | `FLASK_SESSION_SECRET_KEY` changed |
| Codes do not arrive | Email settings are wrong. See [Email codes](OTP_VERIFICATION.md) |
