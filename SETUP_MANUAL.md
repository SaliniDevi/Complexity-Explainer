# Manual Setup Guide
## If Scripts Don't Work - Do This

Simple copy-paste commands to set up everything manually.

---

## Step 1: Create Database

```powershell
# Connect to PostgreSQL
psql -U postgres

# In the psql prompt, type:
CREATE DATABASE complexity_explainer;

# Press Enter, then type:
\q
```

---

## Step 2: Setup Backend

### 2.1 Create Virtual Environment

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Your prompt should now show `(venv)`

### 2.2 Install Dependencies

```powershell
pip install -r requirements.txt
```

Wait 2-3 minutes for installation.

### 2.3 Create .env File

Create a file `backend\.env` with this content:

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=postgres
DATABASE_PASSWORD=YOUR_PASSWORD
DATABASE_NAME=complexity_explainer
OPENAI_API_KEY=sk-your-api-key-here
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
RATE_LIMIT_PER_MINUTE=100
LLM_TIMEOUT=30
PORT=8000
```

**Replace:**
- `YOUR_PASSWORD` with your PostgreSQL password
- `sk-your-api-key-here` with your OpenAI API key

### 2.4 Run Migrations

```powershell
# Still in backend directory with (venv) active
alembic upgrade head
```

You should see: `INFO  [alembic.runtime.migration] Running upgrade  -> 001`

### 2.5 Test Backend

```powershell
pytest tests/ -v
```

Expected: 35 tests pass

---

## Step 3: Setup Frontend

### 3.1 Open New Terminal

Keep backend terminal open, open a new PowerShell window.

### 3.2 Install Dependencies

```powershell
cd frontend
npm install
```

Wait 3-5 minutes for installation.

### 3.3 Create .env File

Create a file `frontend\.env` with this content:

```env
VITE_API_URL=http://localhost:8000
```

---

## Step 4: Start Application

### Terminal 1 - Backend:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Keep this running!**

### Terminal 2 - Frontend:

```powershell
cd frontend
npm run dev
```

You should see:
```
VITE v5.x.x  ready in XXX ms
➜  Local:   http://localhost:5173/
```

**Keep this running too!**

---

## Step 5: Test It!

Open browser: **http://localhost:5173**

Try analyzing this Python code:

```python
def calculate_sum(numbers):
    total = 0
    for num in numbers:
        if num > 0:
            total += num
    return total
```

You should get results in 5-15 seconds!

---

## Troubleshooting

### "psql: command not found"

PostgreSQL is not in your PATH.

**Fix:**
1. Find where PostgreSQL is installed (usually `C:\Program Files\PostgreSQL\15\bin`)
2. Add to PATH:
   - Windows Search → "Environment Variables"
   - Edit "Path" variable
   - Add PostgreSQL bin directory
   - Restart PowerShell

### "python: command not found"

Python is not installed or not in PATH.

**Fix:**
1. Download from: https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"
3. Restart PowerShell

### "node: command not found"

Node.js is not installed.

**Fix:**
1. Download from: https://nodejs.org/
2. Install with default options
3. Restart PowerShell

### "Cannot connect to database"

PostgreSQL service is not running.

**Fix:**
1. Windows Search → "Services"
2. Find "postgresql-x64-15" (or similar)
3. Right-click → Start
4. Try again

### "pip install fails"

**Fix:**
```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Try again
pip install -r requirements.txt
```

### "npm install fails"

**Fix:**
```powershell
# Clear npm cache
npm cache clean --force

# Try again
npm install
```

### "Port 8000 already in use"

**Fix:**
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill it (replace <PID> with the number you see)
taskkill /PID <PID> /F
```

### "alembic: command not found"

Virtual environment not activated.

**Fix:**
```powershell
cd backend
.\venv\Scripts\Activate.ps1
# Now try alembic again
```

---

## Verify Everything Works

### Check Backend:
```powershell
# In browser or PowerShell:
Invoke-WebRequest http://localhost:8000/health
```

Should return: `{"status":"healthy","database":"connected",...}`

### Check Frontend:
Open: http://localhost:5173

Should show the UI.

### Check Database:
```powershell
psql -U postgres -d complexity_explainer
SELECT * FROM analysis_results;
\q
```

---

## Quick Reference

### Start Backend:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend:
```powershell
cd frontend
npm run dev
```

### Run Tests:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/ -v
```

### Check Database:
```powershell
psql -U postgres -d complexity_explainer
```

---

## That's It!

Once setup is complete, you just need to:
1. Start backend (Terminal 1)
2. Start frontend (Terminal 2)
3. Open http://localhost:5173

**Happy coding!** 🎉
