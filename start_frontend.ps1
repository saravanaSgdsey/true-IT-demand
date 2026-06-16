# ITDM AI Platform — Start Frontend
$frontendDir = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "frontend"
Push-Location $frontendDir
Write-Host "Starting ITDM Frontend on http://localhost:5173" -ForegroundColor Green
npm run dev
Pop-Location
