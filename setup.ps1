# ITDM AI Platform — Startup Script (Windows)
Write-Host "╔══════════════════════════════════════════════════╗" -ForegroundColor Yellow
Write-Host "║     ITDM AI Platform — Starting All Services     ║" -ForegroundColor Yellow
Write-Host "╚══════════════════════════════════════════════════╝" -ForegroundColor Yellow

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $rootDir "backend"
$frontendDir = Join-Path $rootDir "frontend"

# Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# --- Backend Setup ---
Write-Host "`n[1/4] Setting up Python virtual environment..." -ForegroundColor Cyan
Push-Location $backendDir

if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "      Virtual environment created." -ForegroundColor Green
}

Write-Host "[2/4] Installing Python dependencies..." -ForegroundColor Cyan
& ".\venv\Scripts\pip.exe" install -r requirements.txt -q
Write-Host "      Dependencies installed." -ForegroundColor Green

Write-Host "[3/4] Seeding database with synthetic data..." -ForegroundColor Cyan
& ".\venv\Scripts\python.exe" seed_data.py
Write-Host "      Database seeded." -ForegroundColor Green

Pop-Location

# --- Frontend Setup ---
Write-Host "[4/4] Installing Node.js dependencies..." -ForegroundColor Cyan
Push-Location $frontendDir
npm install --silent
Write-Host "      Frontend dependencies installed." -ForegroundColor Green
Pop-Location

Write-Host "`n✅ Setup complete!" -ForegroundColor Green
Write-Host "`nTo start the application:" -ForegroundColor Yellow
Write-Host "  Backend:  cd backend && venv\Scripts\uvicorn.exe app.main:app --reload" -ForegroundColor White
Write-Host "  Frontend: cd frontend && npm run dev" -ForegroundColor White
Write-Host "`n  API Docs: http://localhost:8000/api/docs" -ForegroundColor Cyan
Write-Host "  App URL:  http://localhost:5173" -ForegroundColor Cyan
