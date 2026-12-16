$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
}
$clinicPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $clinicPython -m pip install -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& $clinicPython -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'Migration failed. Check DATABASE_URL and the database schema.' }
& $clinicPython -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Tests failed.' }
& $clinicPython -m uvicorn app.main:app --host 127.0.0.1 --port 8001
