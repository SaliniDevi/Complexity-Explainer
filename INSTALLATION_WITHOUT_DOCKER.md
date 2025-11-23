# Installation Guide - Without Docker
## Complexity Explainer - Local Setup

Since you already have PostgreSQL installed, you can run everything locally without Docker!

---

## Prerequisites

✅ **You Already Have:**
- PostgreSQL installed locally
- Windows machine

**You Still Need:**
- Python 3.9+ 
- Node.js 18+
- OpenAI API Key

---

## Quick Check - What You Have

### Check PostgreSQL
```powershell
# Check if PostgreSQL is running
psql --version

# Should show: psql (PostgreSQL) 15.x or similar
```

### Check Python
```powershell
python --version
# Should show: Python 3.9.x or higher

# If not installed, download from: https://www.python.org/downloads/
```

### Check Node.js
```powershell
node --version
# Should show: v18.x or higher

npm --version
# Should show: 9.x or higher

# If not installed, download from: https://nodejs.org/
```

---

## Step-by-Step Installation

### Part 1: Setup Database

#### 1. Create Database

```powershell
# Connect to PostgreSQL
psql -U postgres

# In psql prompt, create database:
CREATE DATABASE complexity_explainer;

# Verify it was created:
\l

# Exit psql:
\q
```

#### 2. Note Your Database Connection Details

You'll need:
- **Host:** `localhost`
- **Port:** `5432` (default)
- **Username:** `postgres` (or your username)
- **Password:** Your PostgreSQL password
- **Database:** `complexity_explainer`

---

### Part 2: Setup Backend (Python/FastAPI)

#### 1. Navigate to Backend Directory

```powershell
cd backend
```

#### 2. Create Virtual Environment (Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Your prompt should now show (venv)
```

#### 3. Install Python Dependencies

```powershell
# Install all required packages
pip install -r requirements.txt

# This will install:
# - FastAPI
# - SQLAlchemy
# - asyncpg
# - Pydantic
# - httpx
# - pytest
# - hypothesis
# - and more...
```

#### 4. Create Environment File

Create a file named `.env` in the `backend` directory:

```powershell
# Create .env file
New-Item -Path .env -ItemType File
```

Edit `backend/.env` and add:

```env
# Database Configuration
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=postgres
DATABASE_PASSWORD=YOUR_PASSWORD
DATABASE_NAME=complexity_explainer

# OpenAI Configuration
OPENAI_API_KEY=sk-your-actual-api-key-here

# Application Configuration
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
RATE_LIMIT_PER_MINUTE=100
LLM_TIMEOUT=30
PORT=8000
```

**⚠️ Important:** Replace:
- `YOUR_PASSWORD` with your PostgreSQL password
- `sk-your-actual-api-key-here` with your real OpenAI API key

#### 5. Run Database Migrations

```powershell
# Still in backend directory with venv activated
alembic upgrade head

# You should see:
# INFO  [alembic.runtime.migration] Running upgrade  -> 001, Initial schema
```

#### 6. Verify Database Schema

```powershell
# Connect to database
psql -U postgres -d complexity_explainer

# Check tables were created:
\dt

# You should see: analysis_results table

# Exit:
\q
```

#### 7. Test Backend Configuration

```powershell
# Test that configuration loads correctly
python verify_config.py

# Should show: Configuration loaded successfully
```

#### 8. Run Backend Tests

```powershell
# Run all tests
pytest tests/ -v

# Expected: 35 tests pass
```

#### 9. Start Backend Server

```powershell
# Start the FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete
```

**Keep this terminal open!** The backend is now running.

#### 10. Verify Backend is Working

Open a **new terminal** and test:

```powershell
# Test health endpoint
Invoke-WebRequest http://localhost:8000/health

# Should return: {"status":"healthy","database":"connected",...}
```

Or open in browser: http://localhost:8000/health

---

### Part 3: Setup Frontend (React/Vite)

#### 1. Open New Terminal

Keep the backend running, open a **new PowerShell terminal**.

#### 2. Navigate to Frontend Directory

```powershell
cd frontend
```

#### 3. Install Node Dependencies

```powershell
# Install all packages
npm install

# This will install:
# - React
# - Vite
# - TailwindCSS
# - Monaco Editor
# - Axios
# - and more...

# This may take 2-3 minutes
```

#### 4. Create Environment File

Create `frontend/.env`:

```powershell
# Create .env file
New-Item -Path .env -ItemType File
```

Edit `frontend/.env` and add:

```env
VITE_API_URL=http://localhost:8000
```

#### 5. Start Frontend Development Server

```powershell
# Start Vite dev server
npm run dev

# You should see:
# VITE v5.x.x  ready in XXX ms
# ➜  Local:   http://localhost:5173/
```

**Keep this terminal open too!** The frontend is now running.

---

## Verification

### You Should Now Have 3 Things Running:

1. **PostgreSQL** - Running as Windows service (background)
2. **Backend** - Terminal 1: `http://localhost:8000`
3. **Frontend** - Terminal 2: `http://localhost:5173`

### Test the Complete Application

#### 1. Open Frontend

Open browser: **http://localhost:5173**

You should see:
- Clean UI with code editor
- Language dropdown
- "Analyze Code" button

#### 2. Run a Test Analysis

1. Select **"Python"** from dropdown
2. Paste this code:
```python
def calculate_sum(numbers):
    total = 0
    for num in numbers:
        if num > 0:
            total += num
    return total
```
3. Click **"Analyze Code"**
4. Wait 5-15 seconds

**Expected Results:**
- ✅ Loading spinner appears
- ✅ Results display with:
  - Plain English explanation
  - Complexity score (0-100)
  - Risk level with color (Low/Medium/High)
  - Refactoring suggestions
  - Analysis ID

#### 3. Verify Database Persistence

```powershell
# Connect to database
psql -U postgres -d complexity_explainer

# Query recent analyses
SELECT id, language, score, risk, created_at 
FROM analysis_results 
ORDER BY created_at DESC 
LIMIT 5;

# You should see your analysis!

# Exit
\q
```

---

## Running the Application (After Initial Setup)

### Every Time You Want to Use the App:

#### Terminal 1 - Backend:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Terminal 2 - Frontend:
```powershell
cd frontend
npm run dev
```

#### Open Browser:
```
http://localhost:5173
```

---

## Stopping the Application

### Stop Backend:
- Press `Ctrl+C` in Terminal 1

### Stop Frontend:
- Press `Ctrl+C` in Terminal 2

### PostgreSQL:
- Keeps running in background (this is fine)
- Or stop via Windows Services if needed

---

## Troubleshooting

### Issue: "Module not found" in Python

**Solution:**
```powershell
# Make sure virtual environment is activated
cd backend
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Cannot connect to database"

**Solution:**
```powershell
# Check PostgreSQL is running
psql -U postgres -l

# If error, start PostgreSQL service:
# Windows Services → PostgreSQL → Start

# Verify connection string in backend/.env
# Make sure password is correct
```

### Issue: "Port 8000 already in use"

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace <PID> with actual PID)
taskkill /PID <PID> /F
```

### Issue: "Port 5173 already in use"

**Solution:**
```powershell
# Find process using port 5173
netstat -ano | findstr :5173

# Kill the process
taskkill /PID <PID> /F
```

### Issue: "OpenAI API error"

**Solution:**
1. Check your API key in `backend/.env`
2. Verify key is valid at: https://platform.openai.com/api-keys
3. Ensure you have credits
4. Restart backend after changing .env

### Issue: Frontend can't connect to backend

**Solution:**
1. Verify backend is running: http://localhost:8000/health
2. Check `frontend/.env` has: `VITE_API_URL=http://localhost:8000`
3. Restart frontend after changing .env

---

## Running Tests

### Backend Tests:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/ -v

# Expected: 35 tests pass
```

### With Coverage:
```powershell
pytest --cov=app --cov-report=html
# Open htmlcov/index.html to see coverage report
```

---

## Development Tips

### Backend Hot Reload

The `--reload` flag means the backend automatically restarts when you change code.

### Frontend Hot Reload

Vite automatically reloads the browser when you change code.

### View Backend Logs

Backend logs appear in Terminal 1 in JSON format.

### View API Documentation

Open: http://localhost:8000/docs

Interactive Swagger UI for testing API endpoints.

---

## Project Structure

```
Complexity_Explainer/
├── backend/
│   ├── venv/              # Python virtual environment
│   ├── app/               # Application code
│   ├── tests/             # Test files
│   ├── migrations/        # Database migrations
│   ├── .env              # Your environment variables
│   └── requirements.txt   # Python dependencies
│
├── frontend/
│   ├── src/              # React source code
│   ├── node_modules/     # Node dependencies
│   ├── .env             # Your environment variables
│   └── package.json      # Node dependencies
│
└── Database: complexity_explainer (in PostgreSQL)
```

---

## Environment Variables Reference

### Backend (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| DATABASE_URL | Full database connection string | `postgresql+asyncpg://postgres:pass@localhost:5432/complexity_explainer` |
| OPENAI_API_KEY | Your OpenAI API key | `sk-...` |
| LOG_LEVEL | Logging verbosity | `INFO` |
| CORS_ORIGINS | Allowed frontend origins | `http://localhost:5173` |
| RATE_LIMIT_PER_MINUTE | API rate limit | `100` |
| LLM_TIMEOUT | LLM request timeout (seconds) | `30` |

### Frontend (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| VITE_API_URL | Backend API URL | `http://localhost:8000` |

---

## Next Steps

### 1. Explore the Application
- Try different programming languages
- Test with complex code
- Check error handling (empty code, etc.)

### 2. View Database
```powershell
psql -U postgres -d complexity_explainer
SELECT * FROM analysis_results;
```

### 3. Check API Documentation
http://localhost:8000/docs

### 4. Run Tests
```powershell
cd backend
pytest tests/ -v
```

### 5. Customize
- Modify complexity scoring in `backend/app/complexity_analyzer.py`
- Adjust UI in `frontend/src/components/`
- Change LLM prompts in `backend/app/llm_service.py`

---

## Advantages of Running Locally (Without Docker)

✅ **Faster startup** - No container overhead  
✅ **Easier debugging** - Direct access to code  
✅ **Hot reload** - Instant code changes  
✅ **Use existing PostgreSQL** - No duplicate database  
✅ **Better IDE integration** - Direct file access  
✅ **Lower resource usage** - No Docker overhead  

---

## Summary Checklist

**Initial Setup:**
- [x] PostgreSQL installed and running
- [ ] Python 3.9+ installed
- [ ] Node.js 18+ installed
- [ ] OpenAI API key obtained
- [ ] Database created: `complexity_explainer`
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] Environment files configured
- [ ] Database migrations run
- [ ] Tests passing

**Running:**
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Can access http://localhost:5173
- [ ] Can analyze code successfully
- [ ] Results saved to database

**You're ready to use Complexity Explainer!** 🎉

---

**Version:** 1.0.0  
**Last Updated:** 2025-11-22  
**Status:** Production Ready ✅
