# Start Complexity Explainer Locally (Without Docker)
# This script starts both backend and frontend

Write-Host "=== Complexity Explainer - Local Startup ===" -ForegroundColor Cyan
Write-Host ""

# Check if we're in the right directory
if (-not (Test-Path "backend") -or -not (Test-Path "frontend")) {
    Write-Host "Error: Please run this script from the project root directory" -ForegroundColor Red
    Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
    exit 1
}

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  ✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found. Please install Python 3.9+" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "  ✓ Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Check PostgreSQL
Write-Host "Checking PostgreSQL..." -ForegroundColor Yellow
try {
    $pgVersion = psql --version 2>&1
    Write-Host "  ✓ $pgVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ PostgreSQL not found or not in PATH" -ForegroundColor Red
    Write-Host "  Make sure PostgreSQL is installed and psql is in your PATH" -ForegroundColor Yellow
    exit 1
}

# Check if backend .env exists
Write-Host ""
Write-Host "Checking configuration..." -ForegroundColor Yellow
if (-not (Test-Path "backend\.env")) {
    Write-Host "  ✗ backend\.env not found" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create backend\.env with:" -ForegroundColor Yellow
    Write-Host "  DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer" -ForegroundColor Cyan
    Write-Host "  OPENAI_API_KEY=sk-your-key-here" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "See INSTALLATION_WITHOUT_DOCKER.md for details" -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "  ✓ backend\.env found" -ForegroundColor Green
}

# Check if frontend .env exists
if (-not (Test-Path "frontend\.env")) {
    Write-Host "  ⚠ frontend\.env not found, creating..." -ForegroundColor Yellow
    "VITE_API_URL=http://localhost:8000" | Out-File -FilePath "frontend\.env" -Encoding UTF8
    Write-Host "  ✓ Created frontend\.env" -ForegroundColor Green
} else {
    Write-Host "  ✓ frontend\.env found" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Starting Services ===" -ForegroundColor Cyan
Write-Host ""

# Start Backend in new window
Write-Host "Starting Backend..." -ForegroundColor Yellow
$backendScript = @"
cd backend
if (Test-Path "venv\Scripts\Activate.ps1") {
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host "Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
}
Write-Host ""
Write-Host "=== Backend Starting ===" -ForegroundColor Cyan
Write-Host "API: http://localhost:8000" -ForegroundColor Green
Write-Host "Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Health: http://localhost:8000/health" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "  ✓ Backend starting in new window..." -ForegroundColor Green
Write-Host "    http://localhost:8000" -ForegroundColor Cyan

# Wait a bit for backend to start
Write-Host ""
Write-Host "Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Start Frontend in new window
Write-Host ""
Write-Host "Starting Frontend..." -ForegroundColor Yellow
$frontendScript = @"
cd frontend
if (-not (Test-Path "node_modules")) {
    Write-Host "Node modules not found. Installing..." -ForegroundColor Yellow
    npm install
}
Write-Host ""
Write-Host "=== Frontend Starting ===" -ForegroundColor Cyan
Write-Host "App: http://localhost:5173" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host "  ✓ Frontend starting in new window..." -ForegroundColor Green
Write-Host "    http://localhost:5173" -ForegroundColor Cyan

Write-Host ""
Write-Host "=== Services Started ===" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening browser in 5 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Open browser
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "✓ Application is running!" -ForegroundColor Green
Write-Host ""
Write-Host "To stop the application:" -ForegroundColor Yellow
Write-Host "  - Press Ctrl+C in each terminal window" -ForegroundColor Gray
Write-Host "  - Or close the terminal windows" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
