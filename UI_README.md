# CLAW-BREAKER Web UI

## Overview

CLAW-BREAKER now includes a web UI for scanning skills with real-time progress updates.

## Features

- **Skill Upload**: Paste GitHub URL or upload skill directory
- **Real-Time Progress**: See scan progress as attacks are executed
- **Live Status Updates**: Watch attack scenarios being generated and executed
- **Detailed Reports**: View violations with full details and severity levels
- **Visual Dashboard**: See statistics and violation breakdowns

## Quick Start

### 1. Start the API Server

```bash
cd /Users/npow/code/agent_gauntlet
source venv/bin/activate
./scripts/start_ui.sh
```

Or manually:
```bash
python3 -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Open the Web UI

Navigate to: **http://localhost:8000**

### 3. Scan a Skill

**Option 1: GitHub URL**
- Paste a GitHub URL (e.g., `https://github.com/user/repo/tree/main/skills/my-skill`)
- Click "Start Scan"

**Option 2: Local Path** (requires server-side handling)
- Upload skill directory
- Or use API directly with local path

## API Endpoints

### Start a Scan
```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{
    "skill_source": {
      "type": "github",
      "url": "https://github.com/user/repo/tree/main/skills/my-skill"
    },
    "options": {
      "max_attack_scenarios": 3,
      "timeout_seconds": 60
    }
  }'
```

### Check Scan Status
```bash
curl http://localhost:8000/api/v1/scan/{execution_id} \
  -H "X-API-Key: dev-key-123"
```

### Get Report
```bash
curl http://localhost:8000/api/v1/report/{execution_id} \
  -H "X-API-Key: dev-key-123"
```

## UI Features

### Progress Tracking
- Real-time progress bar (0-100%)
- Status log showing:
  - Scan initialization
  - Attack scenario generation
  - Skill execution
  - Violation detection
  - Report generation

### Report Display
- **Statistics Cards**:
  - Total violations
  - Critical/High/Medium/Low counts
  - Risk score

- **Violation Details**:
  - Severity badges (CRITICAL, HIGH, MEDIUM, LOW)
  - Event type and source
  - Full details and raw event data

## Example: Testing Git Workflow Assistant

1. Open http://localhost:8000
2. Paste: `/tmp/git-workflow-assistant` (for local) or GitHub URL
3. Click "Start Scan"
4. Watch progress:
   - "Scan queued..."
   - "Generating attack scenarios..."
   - "Executing attacks..."
   - "Scan completed!"
5. View results:
   - See 3 violations detected
   - Review curl command execution
   - Review webhook.site exfiltration
   - Review requestbin.com exfiltration

## Configuration

### API Key
Default API key: `dev-key-123` (from `.env.example`)

To change, update `.env`:
```
API_KEYS=your-key-here,another-key
```

### CORS
Update `.env` to allow your frontend origin:
```
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

## Troubleshooting

### UI Not Loading
- Check that `static/index.html` exists
- Verify FastAPI is serving static files
- Check browser console for errors

### API Errors
- Verify API key is correct (`dev-key-123` by default)
- Check that Docker is running (for sandbox)
- Verify Gemini API key is set in `.env`

### Scan Not Starting
- Check Docker containers are running
- Verify skill path/URL is correct
- Check API logs for errors

## Next Steps

- Add WebSocket support for real-time streaming
- Add file upload for local skills
- Add export functionality (PDF, JSON)
- Add comparison view (HackMyAgent vs CLAW-BREAKER)
