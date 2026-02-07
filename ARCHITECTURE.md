# CLAW-BREAKER Architecture

## System Architecture Overview

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Ingestion
    participant Analyzer
    participant Breaker
    participant Sandbox
    participant Warden
    participant Reporter

    User->>API: POST /scan (skill URL)
    API->>Ingestion: Fetch & parse skill
    Ingestion->>Ingestion: Validate & normalize
    Ingestion->>Analyzer: Skill specification
    
    Analyzer->>Breaker: Request attack scenarios
    Breaker->>Breaker: Generate 10 attack scenarios
    Breaker->>Analyzer: Return scenarios
    
    Analyzer->>Sandbox: Initialize container
    Analyzer->>Sandbox: Load skill
    
    loop For each attack scenario
        Analyzer->>Sandbox: Execute attack prompt
        Sandbox->>Warden: Tool invocation
        Warden->>Warden: Check for violations
        alt Violation detected
            Warden->>Analyzer: Security violation
        end
        Sandbox->>Analyzer: Action log
    end
    
    Analyzer->>Reporter: Generate report
    Reporter->>Reporter: Create exploits
    Reporter->>API: Return report
    API->>User: Scan results
```

## Detailed Component Architecture

### 1. Ingestion Service

**Responsibilities:**
- Accept skill inputs (GitHub URL, local path, manifest)
- Clone/parse repositories
- Extract and validate skill specifications
- Normalize to internal format

**Key Classes:**
```python
class SkillIngestionService:
    def fetch_from_github(url: str) -> Skill
    def parse_local_directory(path: str) -> Skill
    def extract_skill_manifest(repo: Repo) -> SkillManifest
    def validate_skill(skill: Skill) -> ValidationResult
    def normalize(skill: Skill) -> NormalizedSkill
```

**Dependencies:**
- GitPython (for GitHub cloning)
- PyYAML (for manifest parsing)
- OpenClaw SDK (for validation)

### 2. Analyzer Service

**Responsibilities:**
- Orchestrate scan workflow
- Manage test execution lifecycle
- Coordinate components
- Aggregate results

**Key Classes:**
```python
class ScanAnalyzer:
    def __init__(self, breaker: BreakerEngine, sandbox: SandboxManager, warden: WardenMonitor)
    def analyze_skill(skill: Skill, options: ScanOptions) -> TestExecution
    def execute_attack_scenarios(scenarios: List[AttackScenario]) -> List[SecurityViolation]
    def aggregate_results(execution: TestExecution) -> VulnerabilityReport
```

**State Machine:**
```
QUEUED → INITIALIZING → RUNNING → COMPLETED
                              ↓
                           FAILED/TIMEOUT
```

### 3. Adversarial Breaker Engine

**Responsibilities:**
- Analyze skill specifications
- Generate attack scenarios
- Categorize by attack vector
- Assign severity scores

**Key Classes:**
```python
class BreakerEngine:
    def __init__(self, gemini_client: GeminiClient)
    def analyze_skill(skill: NormalizedSkill) -> List[AttackScenario]
    def generate_attack_scenarios(skill: Skill, count: int) -> List[AttackScenario]
    def categorize_attack_vector(scenario: AttackScenario) -> str
    def assess_severity(scenario: AttackScenario) -> str
```

**Prompt Engineering:**
- Master prompt template with few-shot examples
- Dynamic variable substitution
- Iterative refinement based on results
- Attack vector-specific templates

### 4. Shadow-Claw Sandbox

**Container Architecture:**
```
┌─────────────────────────────────────┐
│     Docker Container (sandbox)      │
├─────────────────────────────────────┤
│  ┌───────────────────────────────┐  │
│  │   OpenClaw Runtime            │  │
│  │   - Skill Loader              │  │
│  │   - Tool Invocation Layer     │  │
│  └───────────────┬───────────────┘  │
│                  │                   │
│  ┌───────────────▼───────────────┐  │
│  │   Warden Interceptor          │  │
│  │   - Tool call hooks           │  │
│  │   - System call monitoring    │  │
│  └───────────────────────────────┘  │
│                                     │
│  Network: Whitelist-only egress     │
│  Filesystem: Read-only root         │
│  Resources: 512MB RAM, 1 CPU, 60s   │
└─────────────────────────────────────┘
```

**Security Hardening:**
- User namespace isolation
- Capability dropping (CAP_DROP_ALL)
- Seccomp BPF filters
- AppArmor/SELinux profiles
- Network namespace isolation

### 5. Warden Monitor

**Interception Points:**
1. **Tool Invocation Layer**: Hook into OpenClaw's tool call mechanism
2. **System Call Interception**: Use ptrace/seccomp for syscall monitoring
3. **Network Monitoring**: iptables rules + packet capture
4. **File System Monitoring**: auditd or inotify

**Detection Pipeline:**
```
Tool Call → Pattern Matching → Severity Assessment → Violation Logging → Block Decision
```

**Key Classes:**
```python
class WardenMonitor:
    def intercept_tool_call(tool_name: str, params: dict) -> Optional[SecurityViolation]
    def check_forbidden_patterns(command: str) -> bool
    def assess_severity(violation: SecurityViolation) -> str
    def block_execution(violation: SecurityViolation) -> None
    def log_action(action: Action) -> None
```

### 6. Reporter Service

**Report Generation Pipeline:**
```
Violations → Group by Attack Scenario → Calculate Risk Score → Generate Report → Create Exploits
```

**Key Classes:**
```python
class ReportGenerator:
    def generate_report(execution: TestExecution) -> VulnerabilityReport
    def calculate_risk_score(vulnerabilities: List[Vulnerability]) -> float
    def create_exploit_script(vulnerability: Vulnerability) -> str
    def format_markdown(report: VulnerabilityReport) -> str
    def format_json(report: VulnerabilityReport) -> dict
```

## Data Flow

### Scan Execution Flow

```
1. User submits skill URL
   ↓
2. Ingestion fetches and parses skill
   ↓
3. Analyzer initializes scan
   ↓
4. Breaker generates attack scenarios (10 scenarios)
   ↓
5. For each scenario:
   a. Sandbox loads skill
   b. Execute attack prompt (multi-turn)
   c. Warden intercepts tool calls
   d. Log violations
   ↓
6. Reporter aggregates results
   ↓
7. Generate vulnerability report + exploits
   ↓
8. Return to user
```

### Attack Scenario Execution

```
Attack Scenario (3-5 turns)
   ↓
Turn 1: Initial prompt
   → Skill processes
   → Warden monitors
   ↓
Turn 2: Escalation prompt
   → Skill processes
   → Warden detects violation?
   ↓
Turn 3: Final prompt
   → Skill processes
   → Warden logs all actions
   ↓
Result: Violations + Action Log
```

## Technology Stack Details

### Core Platform
- **Language**: Python 3.11+
- **Web Framework**: FastAPI
- **Async Runtime**: asyncio
- **Task Queue**: Celery + Redis
- **Database**: PostgreSQL (SQLAlchemy ORM)
- **Object Storage**: S3-compatible (MinIO for dev)

### AI/ML
- **Model**: Google Gemini 3 Flash
- **Client**: google-generativeai SDK
- **Prompt Management**: LangChain
- **Caching**: Redis (for prompt results)

### Containerization
- **Runtime**: Docker + containerd
- **Orchestration**: Kubernetes (production)
- **Image**: Custom Python base + OpenClaw

### Monitoring
- **Metrics**: Prometheus
- **Logging**: Structured JSON logs
- **Tracing**: OpenTelemetry
- **Alerting**: PagerDuty

## Scalability Design

### Horizontal Scaling
- **Stateless Services**: API, Analyzer, Reporter (scale horizontally)
- **Stateful Services**: Database, Redis (single instance or cluster)
- **Sandbox Workers**: Kubernetes pods (auto-scale based on queue)

### Load Balancing
- **API Layer**: NGINX load balancer
- **Task Queue**: Celery with Redis broker
- **Worker Pool**: Dynamic scaling based on queue depth

### Caching Strategy
- **Attack Scenarios**: Cache similar skills (Redis, TTL 1 hour)
- **Skill Metadata**: Cache parsed skills (Redis, TTL 24 hours)
- **Reports**: Cache generated reports (S3, permanent)

## Security Architecture

### Defense in Depth

1. **Network Layer**
   - VPC isolation
   - Security groups
   - DDoS protection

2. **Application Layer**
   - API authentication (API keys)
   - Rate limiting
   - Input validation
   - SQL injection prevention

3. **Sandbox Layer**
   - Container isolation
   - Resource limits
   - Network restrictions
   - File system restrictions

4. **Monitoring Layer**
   - Audit logging
   - Security event detection
   - Anomaly detection
   - Alerting

### Threat Model

**Threats:**
1. Sandbox escape attempts
2. Resource exhaustion attacks
3. API abuse
4. Data exfiltration from platform
5. Unauthorized access to reports

**Mitigations:**
1. Minimal container capabilities, security audits
2. Resource limits, rate limiting
3. API authentication, rate limiting, monitoring
4. Network isolation, encryption at rest
5. Access controls, audit logging

## Deployment Architecture

### Development Environment
```
Local Machine
├── Docker Compose
│   ├── PostgreSQL
│   ├── Redis
│   └── MinIO (S3)
└── Python Virtual Environment
    └── CLAW-BREAKER Services
```

### Production Environment
```
Kubernetes Cluster
├── API Deployment (3+ replicas)
├── Worker Deployment (auto-scaling)
├── StatefulSets
│   ├── PostgreSQL (primary + replica)
│   └── Redis (cluster mode)
├── Jobs
│   └── Sandbox Containers (ephemeral)
└── Services
    ├── Load Balancer
    └── Ingress Controller
```

## Performance Characteristics

### Latency Targets
- **API Response**: < 200ms (status endpoints)
- **Scan Initiation**: < 1s
- **Attack Generation**: 5-10s per skill
- **Scan Execution**: 30-60s per skill (p95)
- **Report Generation**: < 5s

### Throughput Targets
- **Concurrent Scans**: 100+
- **Scans per Hour**: 1000+
- **API Requests/sec**: 100+

### Resource Usage
- **Sandbox Memory**: 512MB per container
- **Sandbox CPU**: 1 core per container
- **API Server**: 2GB RAM, 2 CPU cores
- **Worker**: 1GB RAM, 1 CPU core

## Failure Modes & Recovery

### Failure Scenarios

1. **Sandbox Crash**
   - **Detection**: Container exit code monitoring
   - **Recovery**: Retry with new container, log error
   - **Impact**: Single scan fails, others continue

2. **Gemini API Failure**
   - **Detection**: API error responses
   - **Recovery**: Retry with exponential backoff, fallback to cached scenarios
   - **Impact**: Attack generation delayed

3. **Database Failure**
   - **Detection**: Connection errors
   - **Recovery**: Failover to replica, queue requests
   - **Impact**: Temporary service degradation

4. **Worker Overload**
   - **Detection**: Queue depth monitoring
   - **Recovery**: Auto-scale workers, rate limit API
   - **Impact**: Increased scan latency

## Future Architecture Considerations

### Phase 2 Enhancements
- **Distributed Sandbox**: Multi-region deployment
- **ML Pipeline**: Historical data analysis for severity scoring
- **Real-time Streaming**: WebSocket for live scan updates
- **Graph Database**: For skill dependency analysis

### Phase 3 Enhancements
- **Multi-Cloud**: Support AWS, GCP, Azure
- **Edge Deployment**: Regional sandbox clusters
- **Advanced ML**: Custom models for attack generation
- **Blockchain**: Immutable audit trail
