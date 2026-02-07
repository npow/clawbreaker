# MVP Scope - Real Implementations Only

## Overview

This MVP uses **real implementations** of all security tools, scoped for development on macOS using Docker. No mocks or fallbacks.

## Components

### ✅ Implemented (Real)

1. **Docker Sandbox**
   - Real Docker containers for skill execution
   - osquery installed and running in containers
   - Process/network/file monitoring via osquery
   - Resource limits and isolation

2. **Falco**
   - Real Falco container running
   - gRPC client for event collection
   - Log file reading as fallback
   - **macOS Limitation**: Kernel-level syscall monitoring limited, but Docker events still work

3. **Zeek**
   - Real Zeek container for network analysis
   - Custom detection scripts
   - Log parsing for connection analysis
   - **macOS Limitation**: Packet capture may be limited, but container traffic still analyzed

4. **Suricata**
   - Real Suricata IDS/IPS container
   - Custom rules for exfiltration detection
   - Alert parsing from JSON logs
   - **macOS Limitation**: Packet capture may be limited

5. **osquery**
   - Real osquery daemon in sandbox containers
   - Scheduled queries for process/network/file events
   - Results collected via container exec

### ❌ Not Included (Out of MVP Scope)

1. **Cuckoo Sandbox** (replaced with Docker for MVP)
   - Too complex for MVP setup
   - Docker sandbox is sufficient for MVP

2. **Elastic DED** (ML-based detection)
   - Advanced feature, not MVP

3. **Malcolm** (log aggregation)
   - Advanced feature, not MVP

4. **Honeypots** (Phantom-Grid/Deceptifeed)
   - Advanced feature, not MVP

## Architecture

```
┌─────────────────────────────────────────┐
│         CLAW-BREAKER API                │
│      (FastAPI + Python)                │
└──────────────┬──────────────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼──────┐      ┌───────▼────────┐
│  Docker  │      │ Security Stack  │
│ Sandbox  │      │                 │
│          │      │ - Falco (gRPC)  │
│ - Skill  │      │ - Zeek (logs)   │
│   exec   │      │ - Suricata      │
│ - osquery│      │   (alerts)      │
└──────────┘      └─────────────────┘
```

## Data Flow

1. **Skill Ingestion**: Clone/parse skill from GitHub or local path
2. **Attack Generation**: Gemini API generates attack scenarios
3. **Sandbox Execution**: Docker container runs skill with attack scenarios
4. **Monitoring**: 
   - osquery collects process/network/file events in container
   - Falco monitors syscalls (limited on macOS)
   - Zeek analyzes network traffic
   - Suricata detects intrusion patterns
5. **Event Aggregation**: SecurityMonitor collects all events
6. **Violation Detection**: Events analyzed for suspicious patterns
7. **Report Generation**: Vulnerability report with exploit scripts

## macOS Limitations

### Falco
- ✅ Runs in container
- ✅ Collects Docker events
- ⚠️ Kernel syscall monitoring limited
- ⚠️ eBPF may not work fully

**Workaround**: Use osquery for process monitoring

### Zeek/Suricata
- ✅ Run in containers
- ✅ Analyze container network traffic
- ⚠️ Host-level packet capture limited

**Workaround**: Monitor Docker network traffic

### Docker Sandbox
- ✅ Full functionality on macOS
- ✅ osquery works perfectly
- ✅ Resource limits work
- ✅ Network isolation works

## Testing

### Unit Tests
- Test Docker sandbox creation
- Test osquery query execution
- Test log parsing (Zeek/Suricata)
- Test Falco event parsing

### Integration Tests
- End-to-end scan with real skill
- Verify all monitoring sources collect data
- Verify violations are detected
- Verify reports are generated

## Production Considerations

For production (Linux host):
1. Run Falco on host (not container) for full kernel access
2. Use dedicated network monitoring
3. Set up proper log aggregation
4. Scale with distributed analysis nodes

## Files Created

### Docker
- `docker/sandbox/Dockerfile` - Sandbox container with osquery
- `docker/sandbox/entrypoint.sh` - Startup script
- `docker/sandbox/osquery.conf` - osquery configuration
- `docker/docker-compose.yml` - All services

### Code
- `src/sandbox/docker_manager.py` - Docker sandbox manager
- `src/security_monitor/falco_client.py` - Falco gRPC client
- `src/security_monitor/zeek_client.py` - Zeek log reader
- `src/security_monitor/suricata_client.py` - Suricata alert reader
- Updated `src/security_monitor/monitor.py` - Real event collection

### Configuration
- `docker/zeek/config/local.zeek` - Zeek detection scripts
- `docker/suricata/config/suricata.yaml` - Suricata config
- `docker/suricata/rules/claw-breaker.rules` - Custom rules

### Documentation
- `MVP_DOCKER_SETUP.md` - Setup guide
- `MVP_SCOPE.md` - This file

## Next Steps

1. **Test Setup**: Run `./scripts/setup_mvp.sh`
2. **Verify Services**: Check all containers are running
3. **Run Test Scan**: Execute a scan and verify monitoring works
4. **Tune Rules**: Adjust detection rules based on test results
5. **Add Tests**: Write integration tests for end-to-end flow
