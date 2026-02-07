# Technical Decisions & Rationale

This document captures key technical decisions made during the design and implementation of CLAW-BREAKER, along with their rationale and alternatives considered.

---

## TD-001: Python as Primary Language

**Decision:** Use Python 3.11+ as the primary implementation language.

**Rationale:**
- Strong ecosystem for AI/ML (Gemini SDK, LangChain)
- Excellent Docker/containerization support
- FastAPI provides modern async API framework
- Rich testing and tooling ecosystem
- Good integration with OpenClaw (if Python-based)

**Alternatives Considered:**
- **Go**: Better performance, but weaker AI/ML ecosystem
- **Node.js/TypeScript**: Good async, but less mature AI tooling
- **Rust**: Excellent performance/security, but slower development

**Status:** ✅ Approved

---

## TD-002: FastAPI for REST API

**Decision:** Use FastAPI framework for the REST API layer.

**Rationale:**
- Modern async/await support
- Automatic OpenAPI documentation
- Type safety with Pydantic
- High performance (comparable to Node.js)
- Easy WebSocket support for streaming

**Alternatives Considered:**
- **Flask**: Synchronous, requires more boilerplate
- **Django**: Too heavyweight for API-only service
- **Tornado**: Less modern, smaller community

**Status:** ✅ Approved

---

## TD-003: Docker for Sandbox Isolation

**Decision:** Use Docker containers for sandbox isolation.

**Rationale:**
- Industry standard, well-understood
- Good security isolation with proper configuration
- Easy to orchestrate (Docker Compose, Kubernetes)
- Resource limits via cgroups
- Network isolation via Docker networking

**Alternatives Considered:**
- **gVisor**: Better security, but more complex setup
- **Firecracker**: Lower overhead, but less mature tooling
- **VMs**: Better isolation, but much heavier resource usage

**Status:** ✅ Approved  
**Future Consideration:** Evaluate gVisor for enhanced security in Phase 2

---

## TD-004: Gemini 3 Flash for Adversarial Engine

**Decision:** Use Google Gemini 3 Flash with high thinking level for attack generation.

**Rationale:**
- High thinking level enables sophisticated attack scenario generation
- Flash model provides good balance of speed and capability
- Google's API is stable and well-documented
- Cost-effective for high-volume usage
- Supports structured outputs

**Alternatives Considered:**
- **GPT-4**: More capable, but slower and more expensive
- **Claude Sonnet**: Good reasoning, but less structured output support
- **Open-source models**: Lower cost, but require infrastructure and may be less capable

**Status:** ✅ Approved  
**Risk:** API rate limits and costs need monitoring

---

## TD-005: PostgreSQL for Primary Database

**Decision:** Use PostgreSQL for storing scan metadata, executions, and reports.

**Rationale:**
- Robust, battle-tested relational database
- Excellent JSON support for flexible schemas
- Strong ACID guarantees
- Good performance for structured queries
- Rich ecosystem and tooling

**Alternatives Considered:**
- **MongoDB**: Better for document storage, but weaker query capabilities
- **SQLite**: Simpler, but not suitable for production scale
- **TimescaleDB**: Good for time-series, but overkill for our needs

**Status:** ✅ Approved

---

## TD-006: Celery + Redis for Task Queue

**Decision:** Use Celery with Redis broker for async task processing.

**Rationale:**
- Celery is mature and well-integrated with Python
- Redis is fast and supports both broker and result backend
- Good monitoring and debugging tools
- Easy horizontal scaling of workers
- Supports task priorities and scheduling

**Alternatives Considered:**
- **RQ (Redis Queue)**: Simpler, but less features
- **Apache Kafka**: Overkill for our use case
- **RabbitMQ**: More features, but Redis is sufficient

**Status:** ✅ Approved

---

## TD-007: S3-Compatible Storage for Reports

**Decision:** Use S3-compatible object storage (MinIO for dev, S3 for prod) for reports and logs.

**Rationale:**
- Scalable and cost-effective for large files
- Standard API (boto3) works across providers
- Good for archival and long-term storage
- Can serve reports directly via CDN
- MinIO provides local dev environment

**Alternatives Considered:**
- **Database BLOBs**: Not scalable for large reports
- **Local filesystem**: Doesn't scale horizontally
- **Azure Blob/GCS**: Vendor lock-in concerns

**Status:** ✅ Approved

---

## TD-008: Tool Call Interception via Hooks

**Decision:** Intercept tool calls at the OpenClaw runtime level using hooks/interceptors.

**Rationale:**
- Non-invasive approach (doesn't require OpenClaw modifications)
- Can be implemented as a wrapper/middleware layer
- Real-time detection before execution
- Can block dangerous calls

**Alternatives Considered:**
- **Modify OpenClaw source**: Too invasive, maintenance burden
- **System call interception only**: Less precise, harder to attribute to specific tools
- **Post-execution analysis**: Too late, damage already done

**Status:** ✅ Approved  
**Risk:** Requires understanding of OpenClaw's internal architecture

---

## TD-009: Pattern-Based Violation Detection

**Decision:** Use regex patterns and rule-based detection for initial violation identification.

**Rationale:**
- Fast and deterministic
- Easy to understand and maintain
- Low false positive rate for obvious violations
- Can be extended with ML later

**Alternatives Considered:**
- **ML-based detection**: Requires training data, higher latency
- **Heuristic scoring**: Less precise, harder to tune
- **Whitelist approach**: Too restrictive, high false positives

**Status:** ✅ Approved  
**Future Enhancement:** Add ML-based severity scoring in Phase 2

---

## TD-010: Exploit Scripts in Python/Bash

**Decision:** Generate exploit scripts in Python (primary) and Bash (fallback).

**Rationale:**
- Python is widely understood and cross-platform
- Bash is universal for Unix-like systems
- Both are easy to read and modify
- Can include safety warnings and documentation
- Reproducible and testable

**Alternatives Considered:**
- **JSON/YAML**: Less executable, requires interpreter
- **Docker Compose**: Too heavyweight for simple exploits
- **Go/Rust binaries**: Harder to review and modify

**Status:** ✅ Approved

---

## TD-011: Kubernetes for Production Orchestration

**Decision:** Use Kubernetes for production deployment and orchestration.

**Rationale:**
- Industry standard for container orchestration
- Auto-scaling capabilities
- Service discovery and load balancing
- Rolling updates and rollbacks
- Rich ecosystem and tooling

**Alternatives Considered:**
- **Docker Swarm**: Simpler, but less features
- **Nomad**: Good alternative, but smaller ecosystem
- **ECS/EKS**: Vendor lock-in, but managed service benefits

**Status:** ✅ Approved  
**Note:** Start with Docker Compose for MVP, migrate to K8s for production

---

## TD-012: Structured JSON Logging

**Decision:** Use structured JSON logging throughout the application.

**Rationale:**
- Easy to parse and query in log aggregation systems
- Consistent format across all components
- Better for production debugging
- Works well with ELK, Loki, CloudWatch, etc.

**Alternatives Considered:**
- **Plain text logs**: Human-readable, but harder to parse
- **Binary logs**: Efficient, but requires special tools

**Status:** ✅ Approved

---

## TD-013: API Key Authentication

**Decision:** Use API key authentication for initial MVP.

**Rationale:**
- Simple to implement and use
- Sufficient for MVP and early adopters
- Easy to revoke and rotate
- Can upgrade to OAuth2/JWT later

**Alternatives Considered:**
- **OAuth2**: More secure, but complex for MVP
- **JWT tokens**: Good for stateless auth, but requires token management
- **Basic Auth**: Too simple, security concerns

**Status:** ✅ Approved  
**Future Enhancement:** Add OAuth2/JWT in Phase 2

---

## TD-014: WebSocket for Real-Time Updates

**Decision:** Implement WebSocket streaming for real-time scan progress updates.

**Rationale:**
- Better user experience than polling
- Low latency for status updates
- Standard protocol, well-supported
- FastAPI has built-in WebSocket support

**Alternatives Considered:**
- **Server-Sent Events (SSE)**: Simpler, but one-way only
- **Polling**: Simple, but inefficient and higher latency
- **gRPC streaming**: More complex, overkill for our needs

**Status:** ✅ Approved

---

## TD-015: Risk Scoring Algorithm

**Decision:** Use CVSS-style scoring with custom weights for AI-specific factors.

**Rationale:**
- CVSS is industry standard, familiar to security teams
- Customizable for AI/agent-specific vulnerabilities
- Provides consistent severity ratings
- Easy to explain and justify

**Alternatives Considered:**
- **Simple severity levels**: Less precise
- **ML-based scoring**: Requires training data
- **Custom formula**: Less standardized

**Status:** ✅ Approved  
**Future Enhancement:** ML-based scoring in Phase 2

---

## Open Questions / Future Decisions

### Q-001: OpenClaw Integration Method
**Question:** How exactly does OpenClaw expose tool invocation hooks?  
**Status:** Needs investigation  
**Impact:** Critical for Warden implementation

### Q-002: ClawHavoc Dataset Access
**Question:** Do we have access to the 341 malicious skills for testing?  
**Status:** Needs confirmation  
**Impact:** Critical for validation and demo

### Q-003: Sandbox Network Whitelist
**Question:** What domains should be whitelisted for legitimate skill operations?  
**Status:** Needs research  
**Impact:** May cause false positives if too restrictive

### Q-004: Exploit Script Distribution
**Question:** How should we distribute exploit scripts securely?  
**Status:** Needs design  
**Impact:** Security and usability concern

---

## Decision Log Template

For future decisions, use this template:

```markdown
## TD-XXX: [Decision Title]

**Decision:** [What was decided]

**Rationale:**
- [Reason 1]
- [Reason 2]

**Alternatives Considered:**
- [Alternative 1]: [Why rejected]
- [Alternative 2]: [Why rejected]

**Status:** ✅ Approved | ⏳ Pending | ❌ Rejected

**Date:** YYYY-MM-DD
**Decided By:** [Team/Person]
```
