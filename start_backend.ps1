# ITDM AI Platform — Start Backend
$backendDir = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "backend"
Push-Location $backendDir
Write-Host "Starting ITDM Backend API on http://localhost:8000" -ForegroundColor Green
& ".\venv\Scripts\uvicorn.exe" app.main:app --reload --host 0.0.0.0 --port 8000
Pop-Location
