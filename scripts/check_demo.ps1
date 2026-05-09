$ApiUrl = "http://127.0.0.1:8000/health"
$TemporalUrl = "http://localhost:8233"

try {
  $Api = Invoke-RestMethod -Uri $ApiUrl -Method Get
  Write-Host "API OK: $($Api.status) using Temporal at $($Api.temporal_address)"
} catch {
  Write-Host "API not reachable at $ApiUrl"
}

try {
  $Temporal = Invoke-WebRequest -UseBasicParsing -Uri $TemporalUrl -Method Get
  Write-Host "Temporal Web OK: HTTP $($Temporal.StatusCode)"
} catch {
  Write-Host "Temporal Web not reachable at $TemporalUrl"
}

try {
  $Root = Resolve-Path (Join-Path $PSScriptRoot "..")
  $RootPattern = [regex]::Escape($Root.Path)
  $Workers = Get-CimInstance Win32_Process -ErrorAction Stop |
    Where-Object {
      $_.CommandLine -match "app\.worker" -and
      $_.CommandLine -match $RootPattern
    }

  if ($Workers) {
    Write-Host "Worker OK: $($Workers.Count) process entry found."
  } else {
    Write-Host "Worker not found."
  }
} catch {
  Write-Host "Worker process check skipped: process inspection is not permitted here."
}
