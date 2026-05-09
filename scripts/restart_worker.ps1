& (Join-Path $PSScriptRoot "stop_worker.ps1")

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Python = Join-Path $Root ".venv\Scripts\python.exe"
Set-Location $Root

New-Item -ItemType Directory -Force -Path logs | Out-Null

Start-Process `
  -FilePath $Python `
  -ArgumentList @("-m", "app.worker") `
  -WorkingDirectory $Root `
  -RedirectStandardOutput "logs\worker.out.log" `
  -RedirectStandardError "logs\worker.err.log" `
  -WindowStyle Hidden

Write-Host "Worker restarted."
