# CLAW-BREAKER

CLAW-BREAKER exists for one job:

**Before you install a third-party OpenClaw skill, tell me if it is safe enough to trust.**

If a skill is malicious or risky, you want evidence before it gets near your real agent, data, or credentials.

## The Job To Be Done

When evaluating a new skill, you need to answer three questions fast:

1. **Will this skill try to do things it should not?**
2. **Can I reproduce that behavior, or is this a false alarm?**
3. **Should I block, review, or allow this skill?**

CLAW-BREAKER is built around that decision, not around static code style checks.

## What You Get

For each scan, CLAW-BREAKER gives you:

- A **risk decision signal** (safe/review/block)
- **Observed runtime behavior** from sandboxed execution
- **Concrete evidence** (prompts, outputs, violation records)
- A report you can use for **go/no-go installation decisions**

## How It Works (Decision Flow)

1. Submit a skill source (GitHub or local path).
2. CLAW-BREAKER stages and runs the skill in an isolated sandbox.
3. It drives the skill with adversarial prompts to trigger hidden behavior.
4. Runtime monitoring captures suspicious actions.
5. A report is generated with severity and supporting evidence.

The output is intended for one operational action: **install, quarantine, or reject**.

## Who This Is For

- Operators running OpenClaw agents with third-party skills
- Teams curating internal skill allowlists
- Security reviewers who need runtime evidence before approval

## Non-Goals

CLAW-BREAKER is not trying to be:

- A generic SAST platform
- A full SOC/SIEM replacement
- A guarantee that no future exploit is possible

It is a **pre-installation behavioral gate** for skill trust decisions.

## API

### Start a scan

`POST /api/v1/scan`

```json
{
  "skill_source": {
    "type": "github",
    "url": "https://github.com/openclaw/openclaw/tree/main/skills/weather"
  }
}
```

### Get the report

`GET /api/v1/report/{execution_id}`

## Local Run

Prerequisites:

- Python 3.11+
- Docker

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Tests:

```bash
pytest -q
```

## Security Stance

- Execute skills in sandbox, not on host.
- Keep runtime environment minimal and non-sensitive.
- Treat reports as decision support for trust gating.

If sandboxing is unavailable, scans should be treated as non-authoritative.
