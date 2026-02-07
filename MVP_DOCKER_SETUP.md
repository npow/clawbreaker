# MVP Docker Setup for macOS Development

## Overview

This document describes the Docker-based setup for CLAW-BREAKER MVP on macOS. All components are **real implementations** (no mocks), scoped for MVP functionality.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLAW-BREAKER API                     │
│                  (FastAPI + Python)                     │
└─────────────────┬───────────────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌───────▼────────┐
│ Docker Sandbox │  │ Security Stack │
│                │  │                │
│ - Skill exec   │  │ - Falco        │
│ - osquery      │  │ - Zeek         │
│ - Monitoring   │  │ - Suricata     │
└────────────────┘  └────────────────┘
```

## Components

### 1. Docker Sandbox (MVP)

**Purpose**: Execute skills in isolated Docker containers

**Features**:
- Isolated execution environment
- osquery for process/network/file monitoring
- Resource limits (512MB RAM, 1 CPU)
- Read-only filesystem (except /tmp)
- Network isolation

**Setup**:
```bash
# Build sandbox image
cd docker/sandbox
docker build -t claw-breaker-sandbox:latest .

# Or use docker-compose (builds automatically)
docker-compose -f docker/docker-compose.yml build sandbox
```

**Limitations on macOS**:
- Docker Desktop uses a Linux VM, so containers work fine
- Some kernel-level features may be limited

### 2. Falco (Runtime Security Monitoring)

**Purpose**: Kernel-level syscall monitoring

**Setup**:
```bash
docker-compose -f docker/docker-compose.yml up -d falco
```

**macOS Limitations**:
- Falco requires Linux kernel for full functionality
- On macOS Docker Desktop, Falco will start but:
  - Syscall monitoring may be limited
  - eBPF may not work fully
  - Some rules may not trigger

**Workaround**:
- Falco will still collect Docker events (container starts/stops)
- Use osquery for process monitoring as fallback
- Use Zeek/Suricata for network monitoring

**Verification**:
```bash
docker logs claw-breaker-falco
# Should see Falco starting (may have warnings about kernel on macOS)
```

### 3. Zeek (Network Analysis)

**Purpose**: Deep packet inspection and network protocol analysis

**Setup**:
```bash
docker-compose -f docker/docker-compose.yml up -d zeek
```

**macOS Considerations**:
- Requires `network_mode: host` for packet capture
- On macOS Docker Desktop, this may be limited
- Zeek will still analyze network traffic from containers

**Logs Location**: `/var/log/zeek/current/`

**Verification**:
```bash
docker logs claw-breaker-zeek
# Check logs directory
ls -la docker/zeek/logs/
```

### 4. Suricata (IDS/IPS)

**Purpose**: Real-time intrusion detection

**Setup**:
```bash
docker-compose -f docker/docker-compose.yml up -d suricata
```

**macOS Considerations**:
- Requires `network_mode: host` for packet capture
- Similar limitations as Zeek on macOS

**Logs Location**: `/var/log/suricata/`

**Verification**:
```bash
docker logs claw-breaker-suricata
# Check alerts
cat docker/suricata/logs/eve.json | jq 'select(.event_type=="alert")'
```

### 5. osquery (System Visibility)

**Purpose**: Process, network, and file system monitoring

**Setup**:
- Installed in sandbox containers
- Runs automatically when container starts
- Logs to `/var/log/osquery/` in container

**Queries**:
- Process execution events
- Network connections
- File system events
- Suspicious processes

## Quick Start

### 1. Start All Services

```bash
# Start core services
docker-compose -f docker/docker-compose.yml up -d postgres redis minio

# Start security monitoring
docker-compose -f docker/docker-compose.yml up -d falco zeek suricata

# Start API
docker-compose -f docker/docker-compose.yml up -d api
```

### 2. Build Sandbox Image

```bash
cd docker/sandbox
docker build -t claw-breaker-sandbox:latest .
```

### 3. Verify Setup

```bash
# Check all services
docker-compose -f docker/docker-compose.yml ps

# Check Falco (may have warnings on macOS)
docker logs claw-breaker-falco

# Check Zeek
docker logs claw-breaker-zeek

# Check Suricata
docker logs claw-breaker-suricata
```

## Testing

### Test Sandbox Execution

```bash
# Create a test skill directory
mkdir -p /tmp/test-skill
echo "console.log('test')" > /tmp/test-skill/index.js

# Run scan via API
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -d '{
    "source_type": "local",
    "source": "/tmp/test-skill"
  }'
```

### Test Monitoring

```bash
# Check Falco events (if available)
docker exec claw-breaker-falco falco --list-events

# Check Zeek logs
tail -f docker/zeek/logs/current/conn.log

# Check Suricata alerts
tail -f docker/suricata/logs/eve.json | jq 'select(.event_type=="alert")'
```

## macOS-Specific Notes

### Falco Limitations

On macOS Docker Desktop:
- Kernel module loading is restricted
- eBPF may not work fully
- Some syscall monitoring may be limited

**What Still Works**:
- Docker container events
- File system events (via Docker)
- Process events (via osquery)

**Recommendation**: Use osquery + Zeek/Suricata for comprehensive monitoring on macOS.

### Network Monitoring

Zeek and Suricata use `network_mode: host` which:
- Works on Linux hosts
- May be limited on macOS Docker Desktop
- Still captures container-to-container traffic

**Workaround**: Monitor container network via Docker network inspection.

## Production Considerations

For production (Linux host):
1. Run Falco on host (not in container) for full kernel access
2. Use dedicated network monitoring hardware/VM
3. Set up proper log aggregation (ELK stack)
4. Configure Zeek/Suricata with production rules

## Troubleshooting

### Falco Not Starting

```bash
# Check logs
docker logs claw-breaker-falco

# On macOS, warnings about kernel are expected
# Falco will still run but with limited functionality
```

### Zeek/Suricata Not Capturing Packets

```bash
# Check if running with network_mode: host
docker inspect claw-breaker-zeek | grep NetworkMode

# On macOS, packet capture may be limited
# Use Docker network inspection as alternative
```

### osquery Not Running in Sandbox

```bash
# Check sandbox container logs
docker logs <sandbox-container-id>

# Verify osquery is installed
docker exec <sandbox-container-id> osqueryi --version
```

## Next Steps

1. **Test end-to-end**: Run a scan and verify all monitoring works
2. **Tune rules**: Adjust Falco/Zeek/Suricata rules for your use case
3. **Add ML detection**: Integrate Elastic DED for anomaly detection
4. **Scale**: Set up distributed analysis nodes

## References

- [Falco Documentation](https://falco.org/docs/)
- [Zeek Documentation](https://docs.zeek.org/)
- [Suricata Documentation](https://suricata.readthedocs.io/)
- [osquery Documentation](https://osquery.readthedocs.io/)
