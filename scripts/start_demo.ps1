$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Python = Join-Path $Root ".venv\Scripts\python.exe"
Set-Location $Root

New-Item -ItemType Directory -Force -Path logs | Out-Null

docker compose up -d temporal

Start-Process `
  -FilePath $Python `
  -ArgumentList @("-m", "app.worker") `
  -WorkingDirectory $Root `
  -RedirectStandardOutput "logs\worker.out.log" `
  -RedirectStandardError "logs\worker.err.log" `
  -WindowStyle Hidden

Start-Process `
  -FilePath $Python `
  -ArgumentList @("-m", "uvicorn", "app.api:app", "--host", "127.0.0.1", "--port", "8000") `
  -WorkingDirectory $Root `
  -RedirectStandardOutput "logs\api.out.log" `
  -RedirectStandardError "logs\api.err.log" `
  -WindowStyle Hidden

Write-Host "API: http://127.0.0.1:8000"
Write-Host "Temporal Web: http://localhost:8233"
