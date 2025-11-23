# Fix .env File Issue

## Problem
```
ERROR: Configuration validation failed: 1 validation error for Settings
database_url
Field required
```

This means the `.env` file is not being read correctly.

---

## Solution 1: Check File Location

The `.env` file MUST be in the `backend` directory:

```
backend/
  ├── .env          ← Must be here!
  ├── app/
  ├── tests/
  └── requirements.txt
```

**Verify:**
```powershell
# In PowerShell, from project root:
Test-Path backend\.env

# Should return: True
```

---

## Solution 2: Check File Format

The `.env` file must have **NO SPACES** around the `=` sign.

### ❌ WRONG:
```env
DATABASE_URL = postgresql+asyncpg://...
OPENAI_API_KEY = sk-...
```

### ✅ CORRECT:
```env
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/complexity_explainer
OPENAI_API_KEY=sk-your-api-key-here
```

---

## Solution 3: Use the Template

I created a template file for you. Copy it:

```powershell
# From project root
cd backend
copy .env.template .env
notepad .env
```

Then edit these two lines:
1. Replace `YOUR_PASSWORD_HERE` with your PostgreSQL password
2. Replace `sk-YOUR_API_KEY_HERE` with your OpenAI API key

**Example:**
```env
DATABASE_URL=postgresql+asyncpg://postgres:mypassword123@localhost:5432/complexity_explainer
OPENAI_API_KEY=sk-proj-abc123xyz...
```

Save and close.

---

## Solution 4: Check File Encoding

The file must be UTF-8, not UTF-16 or UTF-8 with BOM.

**Fix with PowerShell:**
```powershell
cd backend

# Read content
$content = Get-Content .env -Raw

# Save as UTF-8 without BOM
[System.IO.File]::WriteAllText("$PWD\.env", $content, [System.Text.UTF8Encoding]::new($false))
```

---

## Solution 5: Verify Environment Variables

Test if the config can be loaded:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python verify_config.py
```

Should show: "Configuration loaded successfully"

If it fails, it will tell you which variable is missing.

---

## Complete Working Example

Create `backend\.env` with exactly this content (replace the two values):

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer
OPENAI_API_KEY=sk-YOUR_API_KEY
LLM_TIMEOUT=30
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO
RATE_LIMIT_PER_MINUTE=100
```

**Replace:**
- `YOUR_PASSWORD` → Your PostgreSQL password
- `sk-YOUR_API_KEY` → Your OpenAI API key (starts with `sk-`)

**No spaces around `=`**  
**No quotes around values**  
**Save as UTF-8**

---

## Test It

```powershell
cd backend
.\venv\Scripts\Activate.ps1

# Test config
python verify_config.py

# If that works, run migrations
alembic upgrade head
```

---

## Still Not Working?

### Check what's in your .env file:

```powershell
cd backend
Get-Content .env
```

Make sure you see:
- `DATABASE_URL=postgresql+asyncpg://...` (no spaces!)
- `OPENAI_API_KEY=sk-...` (no spaces!)

### Common Mistakes:

1. **Spaces around =**
   - Wrong: `DATABASE_URL = value`
   - Right: `DATABASE_URL=value`

2. **Quotes around values**
   - Wrong: `DATABASE_URL="value"`
   - Right: `DATABASE_URL=value`

3. **Wrong file location**
   - Wrong: `.env` in project root
   - Right: `backend\.env`

4. **Wrong file name**
   - Wrong: `.env.txt` or `env` or `.env.example`
   - Right: `.env` (exactly)

5. **Hidden file extension**
   - Windows might hide `.txt` extension
   - Make sure it's `.env` not `.env.txt`

---

## Quick Fix Command

```powershell
# Delete old .env and create new one
cd backend
Remove-Item .env -ErrorAction SilentlyContinue

# Create new .env with correct format
@"
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/complexity_explainer
OPENAI_API_KEY=sk-YOUR_API_KEY
LLM_TIMEOUT=30
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO
RATE_LIMIT_PER_MINUTE=100
"@ | Out-File -FilePath .env -Encoding UTF8 -NoNewline

# Now edit it
notepad .env
```

Replace `YOUR_PASSWORD` and `YOUR_API_KEY`, save, and try again!
