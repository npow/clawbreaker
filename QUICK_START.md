# CLAW-BREAKER Quick Start Guide

This guide will help you get started with CLAW-BREAKER development.

## Prerequisites

- Python 3.11 or higher
- Docker and Docker Compose
- PostgreSQL 14+ (or use Docker)
- Redis 6+ (or use Docker)
- Git

## Initial Setup

### 1. Clone Repository

```bash
git clone <repository-url>
cd agent_gauntlet
```

### 2. Create Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements-dev.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env with your configuration
# At minimum, set GEMINI_API_KEY
```

### 5. Start Development Services

```bash
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- Redis (port 6379)
- MinIO (S3-compatible storage, port 9000)

### 6. Initialize Database

```bash
# Run migrations
alembic upgrade head

# Or create initial migration
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### 7. Run Development Server

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: http://localhost:8000

API documentation: http://localhost:8000/docs

## Project Structure Overview

```
src/
├── ingestion/     # Skill fetching and parsing
├── analyzer/      # Scan orchestration
├── breaker/       # Adversarial attack generation
├── warden/        # Security monitoring
├── sandbox/       # Container management
├── reporter/      # Report generation
├── models/        # Data models
├── api/           # REST API routes
└── config/        # Configuration
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_ingestion.py

# Run integration tests
pytest tests/integration/
```

## Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint
flake8 src/ tests/

# Type check
mypy src/

# Run all checks
pre-commit run --all-files
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes

- Write code following the project structure
- Add tests for new functionality
- Update documentation as needed

### 3. Test Your Changes

```bash
pytest
black src/ tests/
mypy src/
```

### 4. Commit and Push

```bash
git add .
git commit -m "feat: description of changes"
git push origin feature/your-feature-name
```

## Common Tasks

### Adding a New API Endpoint

1. Create route handler in `src/api/routes/`
2. Define Pydantic schemas in `src/api/schemas/`
3. Add tests in `tests/unit/test_api.py`
4. Update OpenAPI docs (auto-generated)

### Adding a New Attack Vector Template

1. Create template file in `src/breaker/templates/`
2. Register in `src/breaker/engine.py`
3. Add tests in `tests/unit/test_breaker.py`

### Adding a New Violation Pattern

1. Add pattern to `src/warden/patterns.py`
2. Update severity assessment in `src/warden/severity.py`
3. Add tests in `tests/unit/test_warden.py`

## Debugging

### View Logs

```bash
# Application logs
tail -f logs/app.log

# Docker logs
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
```

### Debug with IPython

```python
# In your code
from IPython import embed; embed()
```

### Database Access

```bash
# Using pgcli
pgcli postgresql://clawbreaker:password@localhost:5432/clawbreaker

# Or psql
psql postgresql://clawbreaker:password@localhost:5432/clawbreaker
```

## API Usage Examples

### Start a Scan

```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{
    "skill_source": {
      "type": "github",
      "url": "https://github.com/user/skill-repo"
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

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart services
docker-compose restart postgres
```

### Docker Issues

```bash
# Rebuild containers
docker-compose build --no-cache

# Clean up
docker-compose down -v
```

## Next Steps

1. Read the [System Design Document](SDD.md) for architecture details
2. Review the [Implementation Plan](IMPLEMENTATION_PLAN.md) for development roadmap
3. Check [Technical Decisions](TECHNICAL_DECISIONS.md) for design rationale
4. Explore [Architecture](ARCHITECTURE.md) for component details

## Getting Help

- Check existing documentation in `docs/`
- Review code comments and docstrings
- Ask questions in team chat/forum
- Create an issue for bugs or feature requests

## Useful Commands Reference

```bash
# Development
uvicorn src.main:app --reload          # Start dev server
pytest                                 # Run tests
black src/                             # Format code
mypy src/                              # Type check

# Docker
docker-compose up -d                   # Start services
docker-compose down                    # Stop services
docker-compose logs -f                 # View logs
docker-compose exec postgres psql -U clawbreaker -d clawbreaker  # DB shell

# Database
alembic revision --autogenerate -m "msg"  # Create migration
alembic upgrade head                      # Apply migrations
alembic downgrade -1                      # Rollback migration

# Git
git checkout -b feature/name            # Create feature branch
git commit -m "feat: description"        # Commit changes
git push origin feature/name             # Push branch
```
