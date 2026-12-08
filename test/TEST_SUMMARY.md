# Test coverage

To run the tests, see the [test guide](README.md).

## Run by `run_all_tests.py`

| File | Covers |
|---|---|
| `test_all_modules.py` | Imports and core modules |
| `test_auth.py` | Accounts and authentication settings |
| `test_auto_approve.py` | Automatic approval by email domain |
| `test_otp.py` | Emailed codes |
| `test_workflow.py` | Creating bins and capturing requests |
| `test_websocket.py` | Live updates |
| `test_ui_features.py` | Pages and styles |
| `test_regressions.py` | 32 tests for fixed bugs, including security, request capture and storage |

## Run separately

| File | Covers |
|---|---|
| `test_smoke.py` | Quick check that the app loads |
| `test_schema_config.py` | PostgreSQL schema setting |
| `test_sap_btp_config.py` | Reading Redis details from Cloud Foundry |
| `test_postgresql_config.py` | Connecting to PostgreSQL; needs a database |
| `test_inspect_view.py` | Sends sample requests to a running app; set `BIN_NAME` in the file to one of your bins, and install the `requests` package |

## Not covered by automated tests

- Sending real email
- A real Redis server
- Building the Docker image
- Browser behavior; use the [inspector test checklist](../docs/TEST_INSPECT_VIEW.md)
