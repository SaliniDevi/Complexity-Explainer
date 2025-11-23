# QUICKSTART - Manual Commands

Forget the scripts. Just copy and paste these commands.

---

## Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL installed
- OpenAI API key

---

## Step 1: Create Database

**Option A - Using pgAdmin:**
1. Open pgAdmin
2. Right-click "Databases" → Create → Database
3. Name: `complexity_explainer`
4. Save

**Option B - Using SQL tool:**
Run this SQL:
```sql
CREATE DATABASE complexity_explainer;
```

---

## Step 2: Setup Backend

### Terminal 1 (Backend):

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies (takes 2-3 minutes)
pip install -r requirements.txt

# Create .env file
# Use notepad or any text editor
notepad .env
```

**In the .env file, paste this** (replace YOUR_PASSWORD and YOUR_API_KEY):

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=postgres
DATABASE_PASSWORD=YOUR_PASSWORD
DATABASE_NAME=complexity_explainer
OPENAI_API_KEY=sk-YOUR_API_KEY_HERE
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
RATE_LIMIT_PER_MINUTE=100
LLM_TIMEOUT=30
PORT=8000
```

Save and close.

```powershell
# Run migrations
alembic upgrade head

# Run tests (optional)
pytest tests/ -v

# Start backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Keep this terminal open!** Backend is now running.

---

## Step 3: Setup Frontend

### Terminal 2 (Frontend):

Open a **NEW** PowerShell window.

```powershell
# Navigate to frontend
cd frontend

# Install dependencies (takes 3-5 minutes)
npm install

# Create .env file
notepad .env
```

**In the .env file, paste this:**

```env
VITE_API_URL=http://localhost:8000
```

Save and close.

```powershell
# Start frontend
npm run dev
```

**Keep this terminal open!** Frontend is now running.

---

## Step 4: Use the App

Open browser: **http://localhost:5173**

Try this Python code:

```python
def hello(name):
    if name:
        return f"Hello, {name}!"
    return "Hello, World!"
```

Click "Analyze Code" and wait 5-15 seconds for results!

---

## Next Time You Want to Run It

### Terminal 1 - Backend:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 - Frontend:
```powershell
cd frontend
npm run dev
```

### Browser:
http://localhost:5173

---

## Stopping the App

Press `Ctrl+C` in each terminal window.

---

## Troubleshooting

### "alembic: command not found"

Make sure virtual environment is activated:
```powershell
cd backend
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` in your prompt.

### "Cannot connect to database"

1. Make sure PostgreSQL is running
2. Check your password in `backend\.env`
3. Verify database exists:
   - Open pgAdmin
   - Look for `complexity_explainer` database

### "Port 8000 already in use"

Kill the process:
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### "OpenAI API error"

1. Check your API key in `backend\.env`
2. Verify it's valid at: https://platform.openai.com/api-keys
3. Make sure you have credits

---

## That's It!

No scripts needed. Just these manual commands.

**Backend:** http://localhost:8000  
**Frontend:** http://localhost:5173  
**API Docs:** http://localhost:8000/docs

Enjoy! 🎉
