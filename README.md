# RequestBin Enterprise

RequestBin gives you a URL that collects the HTTP requests sent to it, so you can read them in your browser. Use it to debug webhooks or to see exactly what an HTTP client sends.

## Features

- **Outlook-style inspector:** a list of requests beside the full details of the one you select
- **Live updates:** new requests appear without reloading the page
- **Request details:** headers, query and form parameters, body, and a cURL command to replay the request
- **Accounts:** registration with emailed codes, admin approval and password reset
- **Private bins:** viewable only from the browser that created them
- **Three storage backends:** memory, Redis or PostgreSQL
- **JSON API**

## Quick start

You need Python 3.14, the version used in production.

```bash
git clone https://github.com/babu3009/requestbin.git
cd requestbin
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python web.py
```

Open <http://localhost:3200> and log in as `admin@requestbin.local` with password `admin123`. These defaults are for local use only.

This keeps everything in memory, so data is lost when you stop the app. To keep it, use [PostgreSQL](docs/POSTGRESQL_QUICKSTART.md) or [Docker Compose](docs/DOCKER_QUICK_START.md).

## Using a bin

1. Log in and select **Create bin**. You can choose a name or make the bin private.
2. Send requests to the bin's URL:

   ```bash
   curl -X POST http://localhost:3200/<bin-name> -H "Content-Type: application/json" -d '{"hello": "world"}'
   ```

   Paths below the bin, such as `/<bin-name>/orders/42`, are captured too.
3. Read them at `http://localhost:3200/<bin-name>?inspect`. You must be logged in.

Sending a request to a bin needs no login. Bins expire 96 hours after they are created, unless you change `BIN_TTL`. See the [inspector guide](docs/INSPECT_VIEW_UPDATE.md) for search and keyboard shortcuts.

## API

| Method and path | Result |
|---|---|
| `POST /api/v1/bins` | Creates a bin. Optional form fields: `private` (`true` or `on`) and `custom_name` |
| `GET /api/v1/bins/<bin>` | Bin details |
| `GET /api/v1/bins/<bin>/requests` | All captured requests |
| `GET /api/v1/bins/<bin>/requests/<id>` | One captured request |
| `GET /api/v1/stats` | Number of bins and requests, and average request size |

Creating a bin needs the session cookie of a logged-in, approved user; there are no API keys. The other calls need no login, so **anyone who knows a public bin's name can read its requests**. Private bins can be read only with the session that created them.

Errors are returned as JSON, such as `{"error": "Bin not found"}`:

| Status | Meaning |
|---|---|
| 400 | The bin name is not allowed |
| 401 | Not logged in |
| 403 | Account not approved, or private bin |
| 404 | Bin or request not found |
| 409 | The bin name is taken |

## Deployment

- [SAP BTP Cloud Foundry](docs/SAP_BTP_DEPLOYMENT.md)
- [Docker](docs/DOCKER_DEPLOYMENT.md)

Run only one instance. Live updates are not shared between processes, and neither are memory-backend data or failed-code counts.

Before going live, set `FLASK_SESSION_SECRET_KEY`, `ADMIN_EMAIL` and `ADMIN_PASSWORD`, and set `REALM=prod` to turn off debug mode. All settings are in the [configuration reference](docs/CONFIG_UPDATE.md).

## Project structure

```
config/       Cloud Foundry manifest samples
docs/         Documentation
requestbin/   The application
  auth/       Users, forms, email
  storage/    Memory, Redis and PostgreSQL backends
  static/     CSS and JavaScript
  templates/  HTML pages
  views/      Pages and API
scripts/      Admin, database and deployment scripts
test/         Tests
web.py        Starts the app
```

## Development

Run the tests from the project folder. See the [test guide](test/README.md) for details.

```bash
python test/run_all_tests.py
```

To contribute, create a branch, add tests for your change, and open a pull request to `master`. Never commit `.env` files or filled-in manifests; commit only the `.sample` versions.

## Documentation

The [documentation index](docs/DOCUMENTATION_UPDATE.md) lists every guide.

## Credits

RequestBin was created by Jeff Lindsay ([progrium](http://progrium.com)). Contributors to this version include [kingster](https://github.com/kingster) (Kinshuk Bairagi), Barry Carlyon and [babu3009](https://github.com/babu3009).

Released under the MIT License. See [LICENCE](LICENCE).
