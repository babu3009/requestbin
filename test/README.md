# Test guide

Run all commands from the project folder, with the packages from `requirements.txt` installed.

## Run all tests

```bash
python test/run_all_tests.py
```

The tests use memory storage and need no database. To run one file, use its name, such as `python test/test_auth.py`. See [Test coverage](TEST_SUMMARY.md) for what each file does.

## Test with another backend

Only `test_regressions.py` supports this. **Use a throwaway database, because the tests add data.** For PostgreSQL:

```bash
STORAGE_BACKEND=postgresql POSTGRES_HOST=localhost POSTGRES_PORT=5432 \
  POSTGRES_DB=requestbin_test POSTGRES_USER=<user> POSTGRES_PASSWORD=<password> \
  python test/test_regressions.py
```

Set every variable, because any you leave out are read from `.env`, which may point to a real database.

## Add a test

Add it to `test_regressions.py`, which uses Python's `unittest`. If you create a new file, start its imports with `import _setup`, so that it can find the app, and add it to `TEST_MODULES` in `run_all_tests.py`. Set environment variables before importing `requestbin`, so that a developer's `.env` file cannot change the result.

## Troubleshooting

| Problem | What to do |
|---|---|
| `No module named` ... | Run `pip install -r requirements.txt` |
| `test_postgresql_config.py` fails or hangs | It needs a running PostgreSQL database |
