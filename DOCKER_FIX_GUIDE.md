# Docker Authentication Error - Fix Guide

## Error Message
```
failed to authorize: failed to fetch oauth token: Post "https://auth.docker.io/token": 
http: server gave HTTP response to HTTPS client
```

## Root Cause
Docker is trying to use HTTP instead of HTTPS to connect to Docker Hub, likely due to:
1. Proxy configuration issues
2. Docker daemon misconfiguration
3. Network/firewall blocking HTTPS

---

## Solution 1: Restart Docker Desktop (Easiest)

### Windows:
1. Right-click Docker Desktop icon in system tray
2. Click "Quit Docker Desktop"
3. Wait 10 seconds
4. Start Docker Desktop from Start Menu
5. Wait for whale icon to be steady (not animating)
6. Try again:
```powershell
docker compose up --build
```

---

## Solution 2: Check Docker Daemon Settings

### Windows:

1. **Open Docker Desktop**
2. **Click Settings (gear icon)**
3. **Go to "Docker Engine"**
4. **Check the JSON configuration**

**If you see proxy settings, remove them:**
```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false
}
```

5. **Click "Apply & Restart"**

---

## Solution 3: Clear Docker Configuration

### Windows (PowerShell as Administrator):

```powershell
# Stop Docker Desktop first

# Remove Docker config
Remove-Item -Path "$env:USERPROFILE\.docker\config.json" -Force -ErrorAction SilentlyContinue

# Restart Docker Desktop
# Try again
```

---

## Solution 4: Check Proxy Settings

### If you're behind a corporate proxy:

1. **Open Docker Desktop → Settings → Resources → Proxies**
2. **Either:**
   - **Option A:** Disable proxy if not needed
   - **Option B:** Configure correct proxy settings:
     ```
     HTTP Proxy: http://your-proxy:port
     HTTPS Proxy: http://your-proxy:port
     No Proxy: localhost,127.0.0.1
     ```

3. **Click "Apply & Restart"**

---

## Solution 5: Use Local Images (Workaround)

If Docker Hub is blocked, pull images manually:

```powershell
# Pull PostgreSQL image
docker pull postgres:15-alpine

# If that fails, try without alpine
docker pull postgres:15

# Then update docker-compose.yml to use postgres:15 instead of postgres:15-alpine
```

---

## Solution 6: Check Windows Firewall

### Windows:

1. **Open Windows Security**
2. **Firewall & network protection**
3. **Allow an app through firewall**
4. **Find "Docker Desktop" and ensure both Private and Public are checked**
5. **Click OK**
6. **Restart Docker Desktop**

---

## Solution 7: Reset Docker to Factory Defaults

### ⚠️ Warning: This will delete all containers, images, and volumes

1. **Open Docker Desktop**
2. **Settings → Troubleshoot**
3. **Click "Reset to factory defaults"**
4. **Confirm**
5. **Wait for Docker to restart**
6. **Try again**

---

## Solution 8: Check Internet Connection

```powershell
# Test connection to Docker Hub
Test-NetConnection -ComputerName registry-1.docker.io -Port 443

# Should show: TcpTestSucceeded : True
```

If this fails, you have a network/firewall issue blocking Docker Hub.

---

## Solution 9: Use Alternative Registry (Advanced)

If Docker Hub is completely blocked, use a mirror:

1. **Open Docker Desktop → Settings → Docker Engine**
2. **Add registry mirrors:**
```json
{
  "registry-mirrors": [
    "https://mirror.gcr.io"
  ]
}
```
3. **Apply & Restart**

---

## Solution 10: Manual Image Download

If all else fails, download images manually:

### Step 1: Download PostgreSQL
```powershell
# Try pulling directly
docker pull postgres:15

# If successful, update docker-compose.yml
```

### Step 2: Update docker-compose.yml

Change:
```yaml
postgres:
  image: postgres:15-alpine
```

To:
```yaml
postgres:
  image: postgres:15
```

---

## Verification

After applying a fix, verify Docker works:

```powershell
# Test Docker
docker run hello-world

# Should download and run successfully
```

If this works, try your compose command again:
```powershell
docker compose up --build
```

---

## Still Not Working?

### Check Docker Desktop Status:

```powershell
# Check Docker version
docker version

# Check Docker info
docker info

# Look for errors in output
```

### Check Docker Desktop Logs:

1. **Docker Desktop → Troubleshoot → View logs**
2. **Look for authentication or network errors**

### Alternative: Run Without Docker

See `INSTALLATION_GUIDE.md` section "Alternative Installation Methods" to run:
- Backend locally with Python
- Frontend locally with Node.js
- PostgreSQL as a Windows service

---

## Most Common Solution

**For 90% of cases, this works:**

1. **Completely quit Docker Desktop**
2. **Wait 10 seconds**
3. **Start Docker Desktop**
4. **Wait for it to fully start**
5. **Try: `docker compose up --build`**

---

## Quick Diagnostic

Run this to diagnose:

```powershell
# Check Docker is running
docker ps

# Check Docker can pull images
docker pull hello-world

# Check network connectivity
Test-NetConnection registry-1.docker.io -Port 443

# Check Docker daemon
docker info | Select-String -Pattern "Server Version"
```

Share the output if you need more help!

---

**Last Updated:** 2025-11-22
