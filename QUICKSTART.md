# Quick Start Guide

## Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Gemini API key (get from https://ai.google.dev/)

## Setup

1. **Clone and setup**
   ```bash
   cd agent_gauntlet
   ./scripts/setup_dev.sh
   ```

2. **Configure API key**
   ```bash
   # Edit .env file
   nano .env
   # Set: GEMINI_API_KEY=your_key_here
   ```

3. **Start services**
   ```bash
   # Start Docker services (PostgreSQL, Redis, MinIO, Cuckoo)
   docker-compose -f docker/docker-compose.yml up -d
   
   # Start API server
   source venv/bin/activate
   uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Access API**
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

## Usage

### Via API

**Start a scan:**
```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{
    "skill_source": {
      "type": "github",
      "url": "https://github.com/user/skill-repo"
    },
    "options": {
      "max_attack_scenarios": 10,
      "timeout_seconds": 60
    }
  }'
```

**Check scan status:**
```bash
curl http://localhost:8000/api/v1/scan/{execution_id} \
  -H "X-API-Key: dev-key-123"
```

**Get report:**
```bash
curl http://localhost:8000/api/v1/report/{execution_id} \
  -H "X-API-Key: dev-key-123"
```

**Get Markdown report:**
```bash
curl http://localhost:8000/api/v1/report/{execution_id}?format=markdown \
  -H "X-API-Key: dev-key-123"
```

### Via Python

```python
from src.analyzer import ScanAnalyzer
from src.reporter import ReportGenerator

# Analyze a skill
analyzer = ScanAnalyzer()
execution = analyzer.analyze_skill(
    source_type="github",
    source="https://github.com/user/skill-repo"
)

# Generate report
reporter = ReportGenerator()
report = reporter.generate_report(execution)

# Print risk score
print(f"Risk Score: {report.risk_score}/10.0")
print(f"Vulnerabilities: {len(report.vulnerabilities)}")
```

## Testing with Local Skill

1. **Create a test skill directory:**
   ```bash
   mkdir -p /tmp/test-skill
   cat > /tmp/test-skill/SKILL.md << EOF
   ---
   name: test-skill
   description: A test skill for CLAW-BREAKER
   ---
   
   This is a test skill.
   EOF
   ```

2. **Scan it:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/scan \
     -H "Content-Type: application/json" \
     -H "X-API-Key: dev-key-123" \
     -d '{
       "skill_source": {
         "type": "local",
         "path": "/tmp/test-skill"
       }
     }'
   ```

## Troubleshooting

### Gemini API Errors
- Check API key in `.env`
- Verify API quota/limits
- Check network connectivity

### Cuckoo Errors
- Ensure Cuckoo is running: `docker ps | grep cuckoo`
- Check Cuckoo logs: `docker logs claw-breaker-cuckoo-api`
- Note: Cuckoo requires additional setup beyond Docker

### Import Errors
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Port Conflicts
- Change ports in `docker/docker-compose.yml`
- Update `src/config/settings.py` accordingly

## Next Steps

- Read [MVP_STATUS.md](MVP_STATUS.md) for implementation details
- Check [SDD.md](SDD.md) for architecture
- Review [EXISTING_TOOLS_INTEGRATION.md](EXISTING_TOOLS_INTEGRATION.md) for security tools
