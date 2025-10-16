@echo off
REM Batch file to run RequestBin with PostgreSQL backend
REM This works better than PowerShell scripts for setting environment variables

echo ========================================================================
echo Starting RequestBin with PostgreSQL Backend
echo ========================================================================
echo.

REM Storage backend configuration
set STORAGE_BACKEND=requestbin.storage.postgresql.PostgreSQLStorage
set POSTGRES_SCHEMA=requestbin_app

REM PostgreSQL connection settings
set POSTGRES_HOST=localhost
set POSTGRES_PORT=55234
set POSTGRES_DB=your-postgres-db
set POSTGRES_USER=your-postgres-user
set POSTGRES_PASSWORD=your-postgres-password

REM Authentication configuration
set ADMIN_EMAIL=admin@requestbin.cfapps.eu10-004.hana.ondemand.com
set ADMIN_PASSWORD=your-admin-password
set AUTO_APPROVE_DOMAINS=tarento.com,ivolve.ai

REM Session configuration
set FLASK_SESSION_SECRET_KEY=your-secret-key

REM Application settings
set MAX_REQUESTS=200
set REALM=local

echo Environment variables set:
echo   STORAGE_BACKEND: PostgreSQL
echo   POSTGRES_HOST: %POSTGRES_HOST%
echo   POSTGRES_PORT: %POSTGRES_PORT%
echo   POSTGRES_DB: %POSTGRES_DB%
echo   POSTGRES_SCHEMA: %POSTGRES_SCHEMA%
echo.
echo Starting application on http://localhost:4000
echo Login with: admin@requestbin.cfapps.eu10-004.hana.ondemand.com / your-admin-password
echo.
echo ========================================================================
echo.

REM Initialize conda for batch (use miniforge3 path)
call C:\ProgramData\miniforge3\Scripts\activate.bat C:\ProgramData\miniforge3

REM Activate requestbin environment
call conda activate requestbin

REM Run the application
python web.py
