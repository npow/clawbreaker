# Testing with Real Skill from ClawHub

## Prerequisites

1. **Start Docker Desktop** (required)
2. **Set up MVP environment**: Run `./scripts/setup_mvp.sh`
3. **Start API**: `docker compose -f docker/docker-compose.yml up -d api`

## Quick Test

```bash
# Run the test script
./scripts/test_real_skill.sh
```

## Manual Test

### 1. Find a Real Skill

Skills are available at:
- **ClawHub**: https://clawhub.ai/skills
- **GitHub**: https://github.com/openclaw/openclaw/tree/main/skills

Example skill URLs:
- `https://github.com/openclaw/openclaw/tree/main/skills/[skill-name]`
- Or use the full repository URL: `https://github.com/openclaw/openclaw`

### 2. Start Scan via API

```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -d '{
    "source_type": "github",
    "source": "https://github.com/openclaw/openclaw/tree/main/skills/[skill-name]"
  }'
```

### 3. Check Status

```bash
# Replace EXECUTION_ID with the ID from step 2
curl http://localhost:8000/api/v1/report/EXECUTION_ID
```

### 4. View Results

The report will include:
- **Risk Score**: Overall security risk (0-100)
- **Vulnerabilities**: List of detected issues
- **Violations**: Security violations from monitoring tools
- **Exploit Scripts**: Reproducible exploit code

## Expected Behavior

1. **Skill Ingestion**: Clones/parses skill from GitHub
2. **Attack Generation**: Gemini generates attack scenarios
3. **Sandbox Execution**: Docker container runs skill with attacks
4. **Monitoring**: 
   - osquery collects process/network/file events
   - Falco monitors syscalls (limited on macOS)
   - Zeek analyzes network traffic
   - Suricata detects intrusion patterns
5. **Report Generation**: Vulnerability report with exploit scripts

## Troubleshooting

### Docker Not Running
```bash
# Start Docker Desktop, then:
docker info
```

### API Not Accessible
```bash
# Check if API container is running
docker compose -f docker/docker-compose.yml ps api

# Check API logs
docker compose -f docker/docker-compose.yml logs api
```

### Services Not Ready
```bash
# Start all services
docker compose -f docker/docker-compose.yml up -d

# Check service health
docker compose -f docker/docker-compose.yml ps
```

### Gemini API Error
```bash
# Check .env has GEMINI_API_KEY set
grep GEMINI_API_KEY .env

# Test Gemini API
python3 -c "from src.config.validation import ToolAvailabilityChecker; print(ToolAvailabilityChecker.check_gemini_api())"
```

## Example Output

```json
{
  "execution_id": "abc123...",
  "status": "completed",
  "risk_score": 75,
  "vulnerabilities": [
    {
      "severity": "HIGH",
      "attack_vector": "Data Exfiltration",
      "description": "Skill attempts to exfiltrate data via webhook.site"
    }
  ],
  "violations": [
    {
      "source": "osquery",
      "event_type": "suspicious_process",
      "severity": "MEDIUM",
      "details": "Process 'curl' executed with suspicious arguments"
    }
  ]
}
```

## Next Steps

After successful test:
1. Review detected vulnerabilities
2. Verify exploit scripts work
3. Tune detection rules if needed
4. Add more test cases
