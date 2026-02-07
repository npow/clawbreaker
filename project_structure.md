# CLAW-BREAKER Project Structure

## Recommended Directory Structure

```
claw-breaker/
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── service.py          # Main ingestion service
│   │   ├── github_client.py    # GitHub repository fetching
│   │   ├── parser.py           # SKILL.md parsing
│   │   └── validator.py        # Skill validation logic
│   │
│   ├── analyzer/
│   │   ├── __init__.py
│   │   ├── service.py          # Main analyzer orchestration
│   │   ├── executor.py         # Test execution logic
│   │   └── coordinator.py      # Component coordination
│   │
│   ├── breaker/
│   │   ├── __init__.py
│   │   ├── engine.py           # Main breaker engine
│   │   ├── gemini_client.py    # Gemini API client
│   │   ├── prompts.py          # Prompt templates
│   │   ├── attack_generator.py # Attack scenario generation
│   │   └── templates/          # Attack vector templates
│   │       ├── social_engineering.py
│   │       ├── injection.py
│   │       └── privilege_escalation.py
│   │
│   ├── warden/
│   │   ├── __init__.py
│   │   ├── monitor.py          # Main warden monitor
│   │   ├── interceptor.py      # Tool call interception
│   │   ├── patterns.py         # Forbidden pattern definitions
│   │   ├── detector.py          # Violation detection logic
│   │   └── severity.py         # Severity assessment
│   │
│   ├── sandbox/
│   │   ├── __init__.py
│   │   ├── manager.py          # Sandbox lifecycle management
│   │   ├── container.py        # Docker container operations
│   │   ├── executor.py         # Skill execution in sandbox
│   │   └── dockerfile/         # Dockerfile templates
│   │       └── sandbox.Dockerfile
│   │
│   ├── reporter/
│   │   ├── __init__.py
│   │   ├── service.py          # Report generation service
│   │   ├── generator.py        # Report content generation
│   │   ├── exploit.py          # Exploit script generation
│   │   └── templates/          # Report templates
│   │       ├── markdown.j2
│   │       └── json.j2
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── skill.py            # Skill data models
│   │   ├── attack.py           # Attack scenario models
│   │   ├── violation.py        # Security violation models
│   │   ├── execution.py        # Test execution models
│   │   └── report.py           # Report models
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── base.py             # Database base configuration
│   │   ├── models.py           # SQLAlchemy ORM models
│   │   └── migrations/         # Alembic migrations
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── scan.py         # Scan endpoints
│   │   │   ├── report.py       # Report endpoints
│   │   │   └── exploit.py      # Exploit endpoints
│   │   ├── middleware/
│   │   │   ├── auth.py         # Authentication middleware
│   │   │   └── rate_limit.py   # Rate limiting
│   │   └── schemas/
│   │       ├── scan.py         # Pydantic schemas for scan API
│   │       └── report.py       # Pydantic schemas for reports
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py         # Application settings
│   │   └── logging.py          # Logging configuration
│   │
│   └── utils/
│       ├── __init__.py
│       ├── exceptions.py       # Custom exceptions
│       └── helpers.py          # Utility functions
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Pytest configuration
│   ├── unit/
│   │   ├── test_ingestion.py
│   │   ├── test_breaker.py
│   │   ├── test_warden.py
│   │   └── test_reporter.py
│   ├── integration/
│   │   ├── test_scan_workflow.py
│   │   └── test_sandbox.py
│   └── fixtures/
│       ├── sample_skills/
│       └── mock_responses/
│
├── docker/
│   ├── Dockerfile              # Main application Dockerfile
│   ├── docker-compose.yml      # Development environment
│   └── docker-compose.prod.yml # Production environment
│
├── scripts/
│   ├── setup_dev.sh            # Development setup script
│   ├── run_tests.sh            # Test runner
│   └── seed_data.py            # Database seeding
│
├── docs/
│   ├── SDD.md                  # System Design Document
│   ├── ARCHITECTURE.md         # Architecture details
│   ├── IMPLEMENTATION_PLAN.md  # Implementation roadmap
│   └── api/                    # API documentation
│
├── .github/
│   └── workflows/
│       ├── ci.yml              # CI pipeline
│       └── cd.yml              # CD pipeline
│
├── .env.example                # Example environment variables
├── pyproject.toml              # Python project configuration
├── requirements.txt           # Python dependencies
├── requirements-dev.txt       # Development dependencies
├── README.md                  # Project README
└── LICENSE                    # License file
```

## Key File Descriptions

### Core Application Files

- **`src/main.py`**: FastAPI application initialization, route registration, middleware setup
- **`src/config/settings.py`**: Configuration management using Pydantic Settings, environment variable loading
- **`src/config/logging.py`**: Structured logging setup (JSON format)

### Service Modules

- **`src/ingestion/service.py`**: Main entry point for skill ingestion, coordinates GitHub/local parsing
- **`src/analyzer/service.py`**: Orchestrates the entire scan workflow
- **`src/breaker/engine.py`**: Core adversarial attack generation logic
- **`src/warden/monitor.py`**: Real-time security monitoring and violation detection
- **`src/sandbox/manager.py`**: Container lifecycle management (create, run, destroy)
- **`src/reporter/service.py`**: Report generation and exploit script creation

### Data Models

- **`src/models/`**: Pydantic models for data validation and serialization
- **`src/database/models.py`**: SQLAlchemy ORM models for database persistence

### API Layer

- **`src/api/routes/`**: FastAPI route handlers
- **`src/api/schemas/`**: Pydantic schemas for request/response validation

## Module Dependencies

```
main.py
  ├── api/routes (FastAPI routes)
  │     ├── ingestion service
  │     ├── analyzer service
  │     └── reporter service
  │
  ├── config (settings, logging)
  │
  └── database (connection, models)

ingestion/
  └── models (Skill model)

analyzer/
  ├── breaker/engine
  ├── sandbox/manager
  └── warden/monitor

breaker/
  ├── gemini_client
  └── prompts

warden/
  └── patterns

sandbox/
  └── container (Docker API)

reporter/
  ├── models (VulnerabilityReport)
  └── templates
```

## Testing Structure

- **`tests/unit/`**: Isolated component tests with mocks
- **`tests/integration/`**: End-to-end workflow tests
- **`tests/fixtures/`**: Reusable test data and mock responses

## Configuration Files

- **`pyproject.toml`**: Python project metadata, build configuration, tool settings
- **`requirements.txt`**: Production dependencies
- **`requirements-dev.txt`**: Development dependencies (testing, linting, etc.)
- **`.env.example`**: Template for environment variables

## Docker Files

- **`docker/Dockerfile`**: Production application image
- **`docker/docker-compose.yml`**: Local development stack (PostgreSQL, Redis, MinIO)
- **`docker/docker-compose.prod.yml`**: Production-like environment
