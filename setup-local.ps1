# Setup Script for Local Installation (Without Docker)
# Run this once to set up everything

Write-Host "=== Complexity Explainer - Local Setup ===" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "Step 1: Checking prerequisites..." -ForegroundColor Yellow
Write-Host ""

$allGood = $true

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  ✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    Write-Host "    Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    $allGood = $false
}

# Check Node.js
try {
    $nodeVersion = node --version
    Write-Host "  ✓ Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found" -ForegroundColor Red
    Write-Host "    Download from: https://nodejs.org/" -ForegroundColor Yellow
    $allGood = $false
}

# Check PostgreSQL
try {
    $pgVersion = psql --version 2>&1
    Write-Host "  ✓ PostgreSQL: $pgVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ PostgreSQL not found" -ForegroundColor Red
    Write-Host "    Make sure PostgreSQL is installed and in PATH" -ForegroundColor Yellow
    $allGood = $false
}

if (-not $allGood) {
    Write-Host ""
    Write-Host "Please install missing prerequisites and run this script again" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Step 2: Database setup..." -ForegroundColor Yellow
Write-Host ""

# Get database credentials
Write-Host "Enter your PostgreSQL credentials:" -ForegroundColor Cyan
$dbUser = Read-Host "PostgreSQL username (default: postgres)"
if ([string]::IsNullOrWhiteSpace($dbUser)) { $dbUser = "postgres" }

$dbPassword = Read-Host "PostgreSQL password" -AsSecureString
$dbPasswordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($dbPassword)
)

Write-Host ""
Write-Host "Creating database..." -ForegroundColor Yellow

# Create database
$env:PGPASSWORD = $dbPasswordPlain
$createDbResult = psql -U $dbUser -c "CREATE DATABASE complexity_explainer;" 2>&1

if ($LASTEXITCODE -eq 0 -or $createDbResult -like '*already exists*') {
    Write-Host "  ✓ Database 'complexity_explainer' ready" -ForegroundColor Green
} else {
    Write-Host "  ✗ Failed to create database" -ForegroundColor Red
    Write-Host "  Error: $createDbResult" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Step 3: OpenAI API Key..." -ForegroundColor Yellow
Write-Host ""

$apiKey = Read-Host "Enter your OpenAI API key (starts with sk-)"

if (-not $apiKey.StartsWith("sk-")) {
    Write-Host "  ⚠ Warning: API key should start with 'sk-'" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Step 4: Backend setup..." -ForegroundColor Yellow
Write-Host ""

# Create backend virtual environment
Write-Host "Creating Python virtual environment..." -ForegroundColor Gray
cd backend
python -m venv venv

if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

Write-Host "  ✓ Virtual environment created" -ForegroundColor Green

# Activate and install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Gray
Write-Host "  (This may take 2-3 minutes)" -ForegroundColor Gray

.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --quiet

if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

Write-Host "  ✓ Python dependencies installed" -ForegroundColor Green

# Create .env file
Write-Host "Creating backend .env file..." -ForegroundColor Gray

$databaseUrl = "postgresql+asyncpg://${dbUser}:${dbPasswordPlain}@localhost:5432/complexity_explainer"

$envContent = @"
# Database Configuration
DATABASE_URL=$databaseUrl
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=$dbUser
DATABASE_PASSWORD=$dbPasswordPlain
DATABASE_NAME=complexity_explainer

# OpenAI Configuration
OPENAI_API_KEY=$apiKey

# Application Configuration
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
RATE_LIMIT_PER_MINUTE=100
LLM_TIMEOUT=30
PORT=8000
"@

$envContent | Out-File -FilePath ".env" -Encoding UTF8

Write-Host "  ✓ Backend .env created" -ForegroundColor Green

# Run migrations
Write-Host "Running database migrations..." -ForegroundColor Gray

alembic upgrade head

if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Failed to run migrations" -ForegroundColor Red
    exit 1
}

Write-Host "  ✓ Database migrations complete" -ForegroundColor Green

# Run tests
Write-Host "Running backend tests..." -ForegroundColor Gray

pytest tests/ -v --tb=short

if ($LASTEXITCODE -ne 0) {
    Write-Host "  ⚠ Some tests failed, but continuing..." -ForegroundColor Yellow
} else {
    Write-Host "  ✓ All backend tests passed" -ForegroundColor Green
}

cd ..

Write-Host ""
Write-Host "Step 5: Frontend setup..." -ForegroundColor Yellow
Write-Host ""

cd frontend

# Create frontend .env
Write-Host "Creating frontend .env file..." -ForegroundColor Gray

"VITE_API_URL=http://localhost:8000" | Out-File -FilePath ".env" -Encoding UTF8

Write-Host "  ✓ Frontend .env created" -ForegroundColor Green

# Install npm dependencies
Write-Host "Installing Node.js dependencies..." -ForegroundColor Gray
Write-Host "  (This may take 3-5 minutes)" -ForegroundColor Gray

npm install

if ($LASTEXITCODE -ne 0) {
    Write-Host "  ✗ Failed to install npm dependencies" -ForegroundColor Red
    exit 1
}

Write-Host "  ✓ Node.js dependencies installed" -ForegroundColor Green

cd ..

Write-Host ""
Write-Host "=== Setup Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "✓ Database created and migrated" -ForegroundColor Green
Write-Host "✓ Backend configured and tested" -ForegroundColor Green
Write-Host "✓ Frontend configured" -ForegroundColor Green
Write-Host ""
Write-Host "=== Next Steps ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start the application, run:" -ForegroundColor White
Write-Host "  .\start-local.ps1" -ForegroundColor Cyan
Write-Host ""
Write-Host "Or manually:" -ForegroundColor White
Write-Host "  Terminal 1: cd backend && .\venv\Scripts\Activate.ps1 && uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host "  Terminal 2: cd frontend && npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "Then open: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "For detailed instructions, see: INSTALLATION_WITHOUT_DOCKER.md" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
