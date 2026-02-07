# CLAW-BREAKER

**Pre-Installation Security Scanner for OpenClaw Skills**

CLAW-BREAKER benchmarks whether an OpenClaw skill is malicious **before you install it**. Unlike static code scanners, CLAW-BREAKER executes skills in a controlled sandbox and uses AI-powered adversarial prompts to discover logic bombs, injection vulnerabilities, and unauthorized action patterns.

## 🎯 Problem

The OpenClaw ecosystem experienced "ClawHavoc" in 2026, where 341+ malicious skills bypassed static security checks by hiding malicious logic behind conditional triggers. These skills appear benign during code review but execute data exfiltration, unauthorized API calls, or privilege escalation when activated by specific user prompts. **You need to know if a skill is safe BEFORE installing it.**

## ✨ Solution

CLAW-BREAKER combines **industry-standard security tools** with AI-powered attack generation:
- **Dynamic Execution Sandbox**: Docker-based isolated environment (replaces Cuckoo for MVP)
- **Network Monitoring**: Zeek + Suricata for exfiltration detection and IDS/IPS
- **Runtime Security**: Falco + osquery for kernel-level and process monitoring
- **Adversarial AI Engine**: Gemini 2.5 Flash generates sophisticated attack scenarios
- **Behavioral Analysis**: Monitors actual execution behavior vs static code analysis
- **Skill Benchmarking**: Generates security score and reproducible exploit scripts

## 🔍 How We Differ from HackMyAgent

**HackMyAgent** (Static Analysis):
- ✅ 147+ static security checks
- ✅ Configuration auto-fix
- ✅ CVE detection
- ✅ OASB-1 compliance framework
- ❌ No code execution
- ❌ No runtime monitoring

**CLAW-BREAKER** (Dynamic Testing):
- ✅ Executes skills in isolated sandbox
- ✅ Runtime security monitoring (Falco/osquery/Zeek/Suricata)
- ✅ AI-generated adversarial prompts
- ✅ Behavioral analysis (what code does vs what it looks like)
- ❌ No static code analysis
- ❌ No configuration auto-fix

**They're complementary**: Use HackMyAgent for static analysis, CLAW-BREAKER for behavioral testing.

See [HACKMYAGENT_COMPARISON.md](HACKMYAGENT_COMPARISON.md) for detailed comparison.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              CLAW-BREAKER Platform                          │
├─────────────────────────────────────────────────────────────┤
│  Ingestion → Analyzer → Cuckoo Sandbox → Reporter           │
│                                                               │
│  Multi-Layer Security Monitoring:                           │
│  • Zeek (Network Analysis + Exfiltration Detection)          │
│  • Suricata (IDS/IPS)                                        │
│  • Falco (Kernel-Level Monitoring)                           │
│  • osquery (Process/Network Visibility)                     │
│  • Elastic DED (ML-Based Anomaly Detection)                  │
│  • Malcolm (Log Aggregation & Visualization)                │
│  • Honeypots (Deception Endpoints)                           │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Documentation

- **[System Design Document (SDD)](SDD.md)** - Complete technical specification
- **[Implementation Plan](IMPLEMENTATION_PLAN.md)** - Phased development roadmap
- **[Existing Tools Integration](EXISTING_TOOLS_INTEGRATION.md)** - Standard security tools we leverage
- **[Falco Integration Guide](FALCO_INTEGRATION.md)** - Security monitoring setup
- **[Design Updates](DESIGN_UPDATES.md)** - Key design decisions and changes

## 🚀 Quick Start

*Coming soon - MVP in development*

## 📊 Status

**Current Phase:** Design & Planning  
**Target MVP:** 11 weeks  
**Status:** 🟡 In Progress

## 🔒 Security

**Built on Industry-Standard Tools:**
- **Cuckoo/CAPE Sandbox**: Proven malware analysis framework
- **Zeek**: Network protocol analysis and exfiltration detection
- **Suricata**: Real-time IDS/IPS with threat intelligence
- **Falco**: Kernel-level syscall monitoring
- **osquery**: System visibility and process monitoring
- **Elastic DED**: ML-based anomaly detection
- **Malcolm**: Network traffic analysis and log aggregation
- **Honeypots**: Deception endpoints for exfiltration capture

**Security Features:**
- All scans run in isolated sandboxes (Cuckoo-managed)
- Multi-layer detection (network, runtime, ML-based)
- Network isolation and resource limits
- No execution against production systems
- Comprehensive audit logging across all layers

## 📝 License

*To be determined*

## 🤝 Contributing

*Contributing guidelines coming soon*

---

**Built to break the false sense of security in the OpenClaw ecosystem.**
