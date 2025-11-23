# Simple Start Script - Just starts backend and frontend

Write-Host "=== Starting Complexity Explainer ===" -ForegroundColor Cyan
Write-Host ""

# Check if backend .env exists
if (-not (Test-Path "backend\.env")) {
    Write-Host "Error: backend\.env not found" -ForegroundColor Red
    Write-Host "Please run setup first: .\setup-no-psql.ps1" -ForegroundColor Yellow
    exit 1
}

# Check if frontend .env exists
if (-not (Test-Path "frontend\.env")) {
    Write-Host "Creating frontend\.env..." -ForegroundColor Yellow
    "VITE_API_URL=http://localhost:8000" | Out-File -FilePath "frontend\.env" -Encoding UTF8
}

Write-Host "Starting Backend..." -ForegroundColor Yellow

# Start backend in new window
$backendCmd = "cd backend; if (Test-Path 'venv\Scripts\Activate.ps1') { .\venv\Scripts\Activate.ps1 }; Write-Host 'Backend starting on http://localhost:8000' -ForegroundColor Green; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

Write-Host "  Backend starting in new window" -ForegroundColor Green
Write-Host "  http://localhost:8000" -ForegroundColor Cyan

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "Starting Frontend..." -ForegroundColor Yellow

# Start frontend in new window
$frontendCmd = "cd frontend; Write-Host 'Frontend starting on http://localhost:5173' -ForegroundColor Green; npm run dev"

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd

Write-Host "  Frontend starting in new window" -ForegroundColor Green
Write-Host "  http://localhost:5173" -ForegroundColor Cyan

Write-Host ""
Write-Host "=== Services Starting ===" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening browser in 5 seconds..." -ForegroundColor Yellow

Start-Sleep -Seconds 5

Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "Application is running!" -ForegroundColor Green
Write-Host ""
Write-Host "To stop: Close the terminal windows or press Ctrl+C in each" -ForegroundColor Gray
Write-Host ""
