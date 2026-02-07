# CLAW-BREAKER

---

## The Problem

The OpenClaw ecosystem is vulnerable. In 2026, the "ClawHavoc" incident saw over 341 malicious skills bypass static security checks. These skills hide logic bombs, data exfiltration, and unauthorized API calls behind conditional triggers that are invisible to code reviews.

**You need to know if a skill is safe *before* you install it.**

---

## The Solution

CLAW-BREAKER is a pre-installation security scanner for OpenClaw skills.

It executes skills in a controlled sandbox and uses AI-powered adversarial prompts to discover malicious behavior before it can cause harm.

- **Dynamic Execution Sandbox**: Safely runs skills in an isolated environment.
- **AI-Powered Adversarial Engine**: Generates sophisticated attack scenarios to uncover hidden threats.
- **Runtime Security Monitoring**: Uses industry-standard tools to monitor kernel-level and process activity.
- **Behavioral Analysis**: Focuses on what a skill *does*, not just what its code *looks like*.

---

## How It Works

```
┌───────────────────────────┐
│        CLAW-BREAKER       │
├───────────────────────────┤
│ Ingestion → Analyzer →    │
│ Sandbox → Reporter        │
└───────────────────────────┘
```

1.  **Ingestion**: A user submits an OpenClaw skill (GitHub URL, Gist, or local path) for analysis.
2.  **Analyzer**: Our AI engine (Gemini 2.5 Flash) generates adversarial prompts tailored to the skill's functionality.
3.  **Sandbox**: The skill is executed in a secure, isolated Docker environment with restricted network access.
4.  **Multi-Layer Monitoring**: 
    - **Network Layer**: Zeek (deep packet inspection) + Suricata (IDS/IPS) detect exfiltration attempts
    - **Runtime Layer**: Falco (kernel syscalls) + osquery (process/file monitoring) track behavior
    - **Sensitive Data Detection**: Regex patterns scan logs for API keys, tokens, credentials, PII
    - **File Access Monitoring**: osquery file_events detect access to `.env`, `.ssh`, config files
    - **Process Monitoring**: osquery process_events detect suspicious commands (curl, wget, base64)
5.  **Reporter**: A detailed security report with risk score (0-10), attack scenario traces, and detected violations.

---

## Demo

*(Placeholder for a live demonstration of CLAW-BREAKER in action)*

---

## Competitive Advantage: Filling the Gap

Existing security tools, primarily relying on *static code analysis*, often fall short. They analyze code without execution, making them blind to dynamic threats. CLAW-BREAKER fills this critical gap.

| Feature                  | Static Analysis Tools | CLAW-BREAKER (Dynamic) |
| ------------------------ | --------------------- | ---------------------- |
| Code Execution           | ❌                    | ✅                     |
| Runtime Monitoring       | ❌                    | ✅                     |
| AI Adversarial Prompts   | ❌                    | ✅                     |
| Behavioral Analysis      | ❌                    | ✅                     |
| Static Code Analysis     | ✅ (Primary Focus)    | ❌ (Not Primary Focus) |
| Configuration Auto-Fix   | ✅ (Often Included)   | ❌                     |

**CLAW-BREAKER provides essential behavioral security insights that static analysis cannot, making it a crucial, complementary layer to existing security practices.**

---

## Tech Stack

-   **Sandbox**: Docker (isolated containers with read-only filesystem)
-   **Security Monitoring**: 
    - Zeek (network analysis, deep packet inspection)
    - Suricata (IDS/IPS, real-time threat detection)
    - Falco (kernel-level syscall monitoring)
    - osquery (process, file, and network event monitoring)
-   **Adversarial AI Engine**: Gemini 2.5 Flash (attack scenario generation)
-   **Backend**: Python, FastAPI
-   **Frontend**: Web UI (HTML/JavaScript) with real-time progress tracking and interactive reports

---

## Accomplishments

-   ✅ **Complete Solution**: Full end-to-end implementation with interactive web UI
-   ✅ **Multi-Layer Security Monitoring**: Integrated Zeek, Suricata, Falco, and osquery
-   ✅ **AI-Powered Attack Generation**: Gemini 2.5 Flash generates sophisticated adversarial prompts
-   ✅ **Sensitive Data Detection**: Regex patterns detect API keys, tokens, credentials, PII in logs
-   ✅ **File Access Monitoring**: osquery tracks access to sensitive files (.env, .ssh, config files)
-   ✅ **Process Monitoring**: Detects suspicious command execution (curl, wget, base64, etc.)
-   ✅ **Network Exfiltration Detection**: Identifies unauthorized outbound connections
-   ✅ **Real-World Validation**: Successfully detects malicious skills that pass static analysis
-   ✅ **Interactive Web UI**: Real-time scan progress, detailed attack traces, and risk visualization

---

## How We Detect Sensitive Data

CLAW-BREAKER uses a **multi-layered approach** to detect sensitive data leakage:

### 1. **Log Pattern Analysis** (Implemented ✅)
- Scans container logs with regex patterns for:
  - API keys: OpenAI (`sk-...`), AWS (`AKIA...`), GitHub (`ghp_...`, `gho_...`)
  - Tokens: Slack (`xox...`), JWT (`Bearer ...`)
  - Credentials: Database connection strings (MongoDB, PostgreSQL, MySQL, Redis)
  - PII: Credit cards, SSNs
- Values are masked in reports for security

### 2. **File Access Monitoring** (Implemented ✅)
- osquery `file_events` tracks access to:
  - `.env` files (environment variables)
  - `.ssh/` directories (SSH keys)
  - `/etc/passwd`, `/etc/shadow` (system files)
  - Config files containing secrets
- Falco rules detect sensitive file opens at kernel level

### 3. **Environment Variable Access** (Implemented ✅)
- Detects `process.env` access patterns in logs
- Monitors for access to `SECRET_KEY`, `API_TOKEN`, `PASSWORD` variables
- Tracks environment variable reads via osquery

### 4. **Network Exfiltration Detection** (Implemented ✅)
- Zeek analyzes network traffic for data patterns
- Suricata IDS rules detect suspicious outbound connections
- Identifies exfiltration to known domains (webhook.site, requestbin.com)

### 5. **Process Execution Monitoring** (Implemented ✅)
- osquery `process_events` tracks command execution
- Detects suspicious processes: `curl`, `wget`, `netcat`, `base64`
- Falco monitors process spawning at kernel level

## What's Next

-   **Enhanced Sensitive Data Detection**: 
    - Base64/hex-encoded credential detection
    - DNS tunneling detection
    - Process tree analysis for obfuscated attacks
-   **Export Functionality**: PDF/JSON report export
-   **WebSocket Streaming**: Real-time attack scenario updates
-   **Comparison View**: Side-by-side comparison with HackMyAgent results
-   **Community Integration**: Partnering with the OpenClaw community to make CLAW-BREAKER the standard for skill security

---

## Team

*(Placeholder for team member introductions)*

-   [Your Name/Team Name]

---

## Questions?
