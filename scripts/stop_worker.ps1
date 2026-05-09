$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$RootPattern = [regex]::Escape($Root.Path)

try {
  $Workers = Get-CimInstance Win32_Process -ErrorAction Stop |
    Where-Object {
      $_.CommandLine -match "app\.worker" -and
      $_.CommandLine -match $RootPattern
    }
} catch {
  Write-Host "Unable to inspect worker processes from this shell."
  exit 1
}

if (-not $Workers) {
  Write-Host "No lead concierge worker process found."
  exit 0
}

$Workers | ForEach-Object {
  Write-Host "Stopping worker process $($_.ProcessId)"
  Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
}
