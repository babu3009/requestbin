# Test script to run RequestBin with proper conda activation

# Set environment variables for PostgreSQL
$env:STORAGE_BACKEND = "requestbin.storage.postgresql.PostgreSQLStorage"
$env:POSTGRES_SCHEMA = "requestbin_app"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "55234"
$env:POSTGRES_DB = "your-postgres-db"
$env:POSTGRES_USER = "your-postgres-user"
$env:POSTGRES_PASSWORD = "your-postgres-password"
$env:ADMIN_EMAIL = "admin@requestbin.cfapps.eu10-004.hana.ondemand.com"
$env:ADMIN_PASSWORD = "your-admin-password"
$env:AUTO_APPROVE_DOMAINS = "tarento.com,ivolve.ai"
$env:FLASK_SESSION_SECRET_KEY = "your-secret-key"
$env:MAX_REQUESTS = "200"
$env:REALM = "local"

Write-Host "Testing user-specific bin history implementation..." -ForegroundColor Green

# Initialize conda for PowerShell
& C:\ProgramData\miniforge3\shell\condabin\conda-hook.ps1
conda activate requestbin

# Run the application
python web.py
