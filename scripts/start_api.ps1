$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Python = Join-Path $Root ".venv\Scripts\python.exe"
Set-Location $Root

& $Python -m uvicorn app.api:app --host 127.0.0.1 --port 8000
