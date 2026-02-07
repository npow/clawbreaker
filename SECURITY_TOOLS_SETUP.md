# Security Tools Setup Guide

## Overview

CLAW-BREAKER uses three main security tools:
1. **Cuckoo Sandbox** - Automated malware/skill analysis
2. **Falco** - Runtime security monitoring (kernel-level)
3. **osquery** - System visibility and process monitoring

## Prerequisites

- Docker and Docker Compose installed
- Linux host (required for Falco - macOS Docker Desktop has limitations)
- At least 4GB RAM available
- 40GB+ disk space for Cuckoo analysis storage

## Quick Setup

### Option 1: Automated Setup Script

```bash
./scripts/setup_security_tools.sh
```

### Option 2: Manual Setup

#### 1. Cuckoo Sandbox

```bash
# Start Cuckoo API
docker-compose -f docker/docker-compose.yml up -d cuckoo-api

# Check status
curl http://localhost:8090/cuckoo/status

# View logs
docker logs claw-breaker-cuckoo-api
```

**Cuckoo Configuration:**
- API runs on port 8090
- Requires PostgreSQL (already in docker-compose)
- Storage in `cuckoo_data` volume
- Analysis nodes need to be configured separately

**Note:** Cuckoo requires additional setup:
- Analysis nodes (VMs or containers) for actual execution
- Network configuration for isolated analysis
- See: https://cuckoo.readthedocs.io/

#### 2. Falco (Runtime Security Monitoring)

**Linux Host:**
```bash
# Start Falco
docker-compose -f docker/docker-compose.yml up -d falco

# Check logs
docker logs claw-breaker-falco

# Test (in another terminal)
sudo cat /etc/shadow  # Should trigger Falco alert
```

**macOS Docker Desktop:**
Falco requires Linux kernel and won't work properly on macOS. Options:
1. Run on Linux host/VM
2. Use Falco in cloud (AWS/GCP)
3. Skip Falco for local development (use simulated violations)

**Falco Configuration:**
- gRPC endpoint: `localhost:5060`
- Custom rules: `docker/falco/rules/claw-breaker-rules.yaml`
- Monitors containers with name prefix: `claw-breaker-sandbox`

#### 3. osquery (System Visibility)

osquery runs **inside** sandbox containers, not as a separate service.

**Setup in Sandbox Container:**
```dockerfile
# In sandbox Dockerfile
RUN apt-get update && apt-get install -y osquery

COPY osquery/config/osquery.conf /etc/osquery/osquery.conf

CMD ["osqueryd", "--config_path=/etc/osquery/osquery.conf"]
```

**Configuration:**
- Config: `docker/osquery/config/osquery.conf`
- Logs: `docker/osquery/logs/`
- Queries run every 5 seconds

## Integration with CLAW-BREAKER

### Current Status

1. **Cuckoo**: ✅ Docker Compose configured
   - Needs: Analysis nodes setup
   - Status: API server ready, execution nodes needed

2. **Falco**: ✅ Docker Compose configured
   - Needs: Linux host (won't work on macOS)
   - Status: Ready on Linux, limited on macOS

3. **osquery**: ✅ Configuration ready
   - Needs: Installed in sandbox containers
   - Status: Config ready, needs container integration

### Testing Integration

```bash
# Test Cuckoo API
curl http://localhost:8090/cuckoo/status

# Test Falco (Linux only)
docker exec claw-breaker-falco falco --version

# Test osquery (in sandbox)
docker exec <sandbox-container> osqueryi --version
```

## Troubleshooting

### Cuckoo Issues

**Problem:** Cuckoo API not responding
```bash
# Check logs
docker logs claw-breaker-cuckoo-api

# Restart
docker-compose restart cuckoo-api

# Check if port is available
netstat -an | grep 8090
```

**Problem:** Analysis nodes not working
- Cuckoo needs separate analysis nodes (VMs/containers)
- See Cuckoo documentation for node setup

### Falco Issues

**Problem:** Falco not starting on macOS
- **Expected**: Falco requires Linux kernel
- **Solution**: Run on Linux host or skip for local dev

**Problem:** Falco not detecting events
```bash
# Check Falco logs
docker logs claw-breaker-falco

# Verify container names match rules
docker ps --format "{{.Names}}"

# Test with known command
docker exec <sandbox> curl https://evil.com
```

### osquery Issues

**Problem:** osquery not running in container
```bash
# Check if installed
docker exec <sandbox> which osqueryd

# Check config
docker exec <sandbox> cat /etc/osquery/osquery.conf

# Check logs
docker exec <sandbox> ls -la /var/log/osquery
```

## Alternative: Development Mode

For local development on macOS, you can:

1. **Skip Cuckoo**: Use mock sandbox execution
2. **Skip Falco**: Use simulated violations
3. **Skip osquery**: Use basic process monitoring

The system will still work, just without real security monitoring.

## Production Setup

For production, you need:

1. **Linux host** (for Falco)
2. **Cuckoo analysis nodes** (VMs or containers)
3. **osquery in sandbox containers**
4. **Network monitoring** (Zeek/Suricata)
5. **Log aggregation** (Malcolm/Elastic)

See `EXISTING_TOOLS_INTEGRATION.md` for full production setup.

## Files Created

- `docker/docker-compose.yml` - Updated with Falco/osquery
- `docker/falco/rules/claw-breaker-rules.yaml` - Custom Falco rules
- `docker/falco/config/falco.yaml` - Falco configuration
- `docker/osquery/config/osquery.conf` - osquery configuration
- `scripts/setup_security_tools.sh` - Setup script

## Next Steps

1. Run setup script: `./scripts/setup_security_tools.sh`
2. Start services: `docker-compose -f docker/docker-compose.yml up -d`
3. Test integration: See testing commands above
4. Configure Cuckoo nodes: See Cuckoo documentation
