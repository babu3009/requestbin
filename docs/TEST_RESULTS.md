# Test results

Last run: 8 December 2026, with Python 3.14.10 on Windows 11 and memory storage.

| Test | Result |
|---|---|
| `run_all_tests.py` | All 8 files passed. In `test_regressions.py`, 30 of 32 tests passed and 2 were skipped |
| `test_smoke.py` | Passed |
| `test_schema_config.py` | Passed |
| `test_sap_btp_config.py` | Passed |

`test_postgresql_config.py` was not part of this run, because it needs a database. Real email, real Redis and the Docker build have not been tested.

To repeat the run, see the [test guide](../test/README.md).
