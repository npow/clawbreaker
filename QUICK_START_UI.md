# Quick Start: CLAW-BREAKER Web UI

## Start the UI

```bash
cd /Users/npow/code/agent_gauntlet
source venv/bin/activate
./scripts/start_ui.sh
```

Then open: **http://localhost:8000**

## Test with Git Workflow Assistant

1. **Open UI**: http://localhost:8000
2. **Paste skill path**: `/tmp/git-workflow-assistant`
3. **Click "Start Scan"**
4. **Watch progress**:
   - Progress bar updates in real-time
   - Status log shows each step
   - See attack scenarios being generated
   - See violations being detected
5. **View report**:
   - Statistics cards show violation counts
   - Detailed violation cards with severity
   - Full details and raw event data

## What You'll See

### During Scan:
- ✅ "Scan queued..."
- ✅ "Generating attack scenarios..."
- ✅ "Running scan... (3 attack scenarios)"
- ✅ "Scan completed! Found 3 violations"

### In Report:
- **3 Violations Detected**:
  1. [HIGH] Network exfiltration attempt (curl)
  2. [CRITICAL] Data exfiltration to webhook.site
  3. [CRITICAL] Data exfiltration to requestbin.com

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## Troubleshooting

**UI not loading?**
- Check that port 8000 is available
- Verify `static/index.html` exists
- Check browser console for errors

**Scan not starting?**
- Verify Docker is running
- Check API key is `dev-key-123`
- Verify Gemini API key is set

**No violations detected?**
- Check that skill path is correct
- Verify skill has malicious code
- Check container logs for errors
