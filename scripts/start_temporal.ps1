$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $Root

docker compose up -d temporal
