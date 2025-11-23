# Manual Testing Guide
## Complexity Explainer - End-to-End Validation

This guide provides step-by-step instructions for manually testing the complete system.

---

## Prerequisites

### Required Software
- Docker Desktop (or Docker Engine + Docker Compose)
- OpenAI API Key
- Web browser (Chrome, Firefox, Safari, or Edge)
- Terminal/Command Prompt

### System Requirements
- Available ports: 5432 (PostgreSQL), 8000 (Backend), 5173 (Frontend)
- At least 2GB free RAM
- Internet connection (for LLM API calls)

---

## Quick Start

### 1. Set Environment Variables

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="sk-your-api-key-here"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=sk-your-api-key-here
```

**macOS/Linux:**
```bash
export OPENAI_API_KEY="sk-your-api-key-here"
```

### 2. Start the Application

```bash
# Navigate to project root
cd /path/to/Complexity_Explainer

# Start all services
docker-compose up --build
```

**Expected Output:**
```
✓ PostgreSQL starting...
✓ Backend starting...
✓ Frontend starting...
✓ All services healthy
```

### 3. Verify Services

Open these URLs in your browser:

1. **Frontend:** http://localhost:5173
   - Should show the Complexity Explainer UI
   
2. **Backend Health:** http://localhost:8000/health
   - Should return: `{"status": "healthy", "database": "connected", ...}`
   
3. **Backend API Docs:** http://localhost:8000/docs
   - Should show interactive API documentation

---

## Test Scenarios

### Test 1: Simple Python Code (Happy Path)

**Objective:** Verify complete analysis workflow

**Steps:**
1. Open http://localhost:5173
2. Select **"Python"** from the language dropdown
3. Paste this code:
```python
def calculate_total(items):
    total = 0
    for item in items:
        if item > 0:
            total += item
    return total
```
4. Click **"Analyze Code"**

**Expected Results:**
- ✅ Loading spinner appears
- ✅ Results appear within 5-15 seconds
- ✅ **Explanation:** Plain English description of the code
- ✅ **Score:** Number between 0-100 (likely 20-40 for this simple code)
- ✅ **Risk Level:** "Low" with green badge
- ✅ **Suggestions:** 3-5 bullet points
- ✅ **Analysis ID:** UUID displayed at top

**Screenshot Location:** Take a screenshot for documentation

---

### Test 2: Complex JavaScript Code (Medium Risk)

**Objective:** Verify higher complexity scoring

**Steps:**
1. Clear the editor
2. Select **"JavaScript"**
3. Paste this code:
```javascript
function processData(data) {
    if (data) {
        if (data.length > 0) {
            for (let i = 0; i < data.length; i++) {
                if (data[i].active) {
                    if (data[i].value > 100) {
                        console.log("High value");
                    } else if (data[i].value > 50) {
                        console.log("Medium value");
                    } else {
                        console.log("Low value");
                    }
                }
            }
        }
    }
}
```
4. Click **"Analyze Code"**

**Expected Results:**
- ✅ **Score:** Higher than Test 1 (likely 40-60)
- ✅ **Risk Level:** "Medium" with yellow badge
- ✅ **Suggestions:** Include reducing nesting, extracting functions

---

### Test 3: Highly Complex Code (High Risk)

**Objective:** Verify high complexity detection

**Steps:**
1. Clear the editor
2. Select **"Java"**
3. Paste this code:
```java
public class ComplexProcessor {
    public void process(List<Item> items) {
        for (Item item : items) {
            if (item != null) {
                if (item.isActive()) {
                    if (item.getCategory() != null) {
                        switch (item.getCategory()) {
                            case "A":
                                if (item.getValue() > 100) {
                                    for (Tag tag : item.getTags()) {
                                        if (tag.isValid()) {
                                            processTag(tag);
                                        }
                                    }
                                }
                                break;
                            case "B":
                                if (item.getValue() > 50) {
                                    processItemB(item);
                                }
                                break;
                            default:
                                processDefault(item);
                        }
                    }
                }
            }
        }
    }
}
```
4. Click **"Analyze Code"**

**Expected Results:**
- ✅ **Score:** High (likely 60-80)
- ✅ **Risk Level:** "High" with red badge
- ✅ **Suggestions:** Include breaking down function, reducing nesting

---

### Test 4: Empty Code (Validation Error)

**Objective:** Verify client-side validation

**Steps:**
1. Clear the editor completely
2. Click **"Analyze Code"**

**Expected Results:**
- ✅ Error message appears immediately
- ✅ Message: "Code cannot be empty" or similar
- ✅ No API request sent (check browser Network tab)
- ✅ No loading spinner

---

### Test 5: Large Code (Warning Display)

**Objective:** Verify character count warning

**Steps:**
1. Paste code with >10,000 characters
2. Observe the editor

**Expected Results:**
- ✅ Character count displayed
- ✅ Warning message: "Large code may take longer to process"
- ✅ Warning color (yellow/orange)

---

### Test 6: Invalid Language (Backend Validation)

**Objective:** Verify backend validation

**Steps:**
1. Open browser DevTools (F12)
2. Go to Console tab
3. Run this JavaScript:
```javascript
fetch('http://localhost:8000/api/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    code: 'print("hello")',
    language: 'invalid-language'
  })
})
.then(r => r.json())
.then(console.log)
```

**Expected Results:**
- ✅ HTTP 400 Bad Request
- ✅ Error response with validation message
- ✅ Message indicates invalid language

---

### Test 7: Rate Limiting

**Objective:** Verify rate limiting works

**Steps:**
1. Open browser DevTools Console
2. Run this JavaScript to send 105 requests rapidly:
```javascript
for (let i = 0; i < 105; i++) {
  fetch('http://localhost:8000/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      code: 'print("test")',
      language: 'python'
    })
  }).then(r => console.log(`Request ${i}: ${r.status}`));
}
```

**Expected Results:**
- ✅ First ~100 requests: HTTP 200 or 503 (if LLM fails)
- ✅ Requests 101+: HTTP 429 (Too Many Requests)
- ✅ Error message about rate limit

---

### Test 8: Database Persistence

**Objective:** Verify results are saved to database

**Steps:**
1. Complete Test 1 (Simple Python Code)
2. Note the Analysis ID from the results
3. Open a terminal and run:
```bash
docker exec -it complexity-explainer-db psql -U postgres -d complexity_explainer
```
4. In the PostgreSQL prompt, run:
```sql
SELECT id, language, score, risk, created_at 
FROM analysis_results 
ORDER BY created_at DESC 
LIMIT 5;
```
5. Type `\q` to exit

**Expected Results:**
- ✅ Your analysis appears in the results
- ✅ Analysis ID matches what was displayed
- ✅ Language, score, and risk are correct
- ✅ Timestamp is recent

---

### Test 9: LLM Service Error Handling

**Objective:** Verify graceful handling of LLM failures

**Steps:**
1. Stop the backend:
```bash
docker-compose stop backend
```
2. Restart with invalid API key:
```bash
docker-compose up backend -e OPENAI_API_KEY=invalid-key
```
3. Try to analyze code

**Expected Results:**
- ✅ Error message appears
- ✅ Message: "Service unavailable" or similar
- ✅ HTTP 503 status
- ✅ No crash, UI remains functional

**Cleanup:**
```bash
docker-compose down
docker-compose up
```

---

### Test 10: Health Endpoint

**Objective:** Verify health monitoring

**Steps:**
1. Open http://localhost:8000/health
2. Observe the response
3. Stop the database:
```bash
docker-compose stop postgres
```
4. Refresh http://localhost:8000/health
5. Restart database:
```bash
docker-compose start postgres
```

**Expected Results:**
- ✅ Step 2: `{"status": "healthy", "database": "connected"}`
- ✅ Step 4: `{"status": "unhealthy", "database": "disconnected"}`
- ✅ After Step 5: Returns to healthy

---

## Verification Checklist

### Functional Requirements
- [ ] Code submission works
- [ ] Syntax highlighting works
- [ ] Language selection works
- [ ] Complexity score calculated (0-100)
- [ ] Risk classification correct (Low/Medium/High)
- [ ] Risk color coding correct (green/yellow/red)
- [ ] Plain-English explanation generated
- [ ] Refactoring suggestions provided
- [ ] Analysis ID displayed
- [ ] Results persist to database

### Error Handling
- [ ] Empty code rejected
- [ ] Invalid language rejected
- [ ] Large requests rejected (>50KB)
- [ ] Rate limiting enforced (100/min)
- [ ] LLM timeout handled gracefully
- [ ] Database errors don't crash app
- [ ] User-friendly error messages

### Performance
- [ ] Analysis completes in <15 seconds
- [ ] UI remains responsive during analysis
- [ ] Loading indicators work
- [ ] Smooth animations

### Security
- [ ] CORS configured correctly
- [ ] Rate limiting active
- [ ] Request size limits enforced
- [ ] No sensitive data in logs
- [ ] API keys not exposed

### User Experience
- [ ] UI is intuitive
- [ ] Error messages are clear
- [ ] Loading states are obvious
- [ ] Results are well-formatted
- [ ] Responsive design works

---

## Troubleshooting

### Issue: "Port already in use"
**Solution:**
```bash
# Find and kill process using the port
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

### Issue: "Database connection failed"
**Solution:**
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Issue: "LLM service unavailable"
**Solution:**
1. Verify OpenAI API key is set correctly
2. Check API key has credits
3. Verify internet connection
4. Check backend logs:
```bash
docker-compose logs backend
```

### Issue: "Frontend not loading"
**Solution:**
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose up frontend
```

### Issue: "Tests failing"
**Solution:**
```bash
# Run tests with verbose output
docker-compose exec backend pytest -v

# Check specific test
docker-compose exec backend pytest tests/test_database.py -v
```

---

## Performance Benchmarks

### Expected Response Times
- **Complexity Calculation:** <100ms
- **LLM Generation:** 3-10 seconds
- **Database Write:** <50ms
- **Total Analysis:** 5-15 seconds

### Resource Usage
- **Backend Memory:** ~200-300MB
- **Frontend Memory:** ~100-150MB
- **PostgreSQL Memory:** ~50-100MB
- **Total:** ~400-550MB

---

## Logs and Debugging

### View All Logs
```bash
docker-compose logs -f
```

### View Backend Logs Only
```bash
docker-compose logs -f backend
```

### View Last 100 Lines
```bash
docker-compose logs --tail=100 backend
```

### Search Logs
```bash
docker-compose logs backend | grep "ERROR"
```

---

## Cleanup

### Stop Services
```bash
docker-compose down
```

### Remove All Data (including database)
```bash
docker-compose down -v
```

### Remove Images
```bash
docker-compose down --rmi all
```

---

## Success Criteria

The system passes end-to-end validation if:

✅ All 10 test scenarios pass  
✅ All items in verification checklist are checked  
✅ No critical errors in logs  
✅ Performance meets benchmarks  
✅ Database persistence works  
✅ Error handling is graceful  

---

## Next Steps After Validation

1. **Document any issues found**
2. **Take screenshots of successful tests**
3. **Export database for backup**
4. **Prepare for production deployment**
5. **Update deployment documentation**

---

## Support

If you encounter issues:
1. Check the troubleshooting section
2. Review logs for error messages
3. Verify all prerequisites are met
4. Check the E2E_VALIDATION_REPORT.md for technical details

---

**Last Updated:** 2025-11-22  
**Version:** 1.0.0
