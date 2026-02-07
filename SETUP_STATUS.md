# Security Tools Setup Status

## What's Been Set Up

### ✅ Configuration Files Created

1. **Cuckoo Sandbox**
   - ✅ Docker Compose service configured
   - ✅ API endpoint: `http://localhost:8090`
   - ✅ Volume for data storage
   - ⚠️  **Needs**: Analysis nodes setup (VMs/containers)

2. **Falco Runtime Security**
   - ✅ Docker Compose service configured
   - ✅ Custom rules: `docker/falco/rules/claw-breaker-rules.yaml`
   - ✅ gRPC endpoint: `localhost:5060`
   - ⚠️  **Needs**: Linux host (won't work on macOS Docker Desktop)

3. **osquery System Visibility**
   - ✅ Configuration: `docker/osquery/config/osquery.conf`
   - ✅ Scheduled queries for process/network/file monitoring
   - ⚠️  **Needs**: Installed in sandbox containers

## Why They're Not Running

### Cuckoo
- **Issue**: Cuckoo requires analysis nodes (VMs or containers) for actual execution
- **Current**: Only API server is configured
- **Solution**: Need to set up analysis nodes (see Cuckoo docs)

### Falco
- **Issue**: Requires Linux kernel for syscall monitoring
- **Current**: Configured but won't work on macOS Docker Desktop
- **Solution**: Run on Linux host or use cloud instance

### osquery
- **Issue**: Needs to be installed in sandbox containers
- **Current**: Configuration ready, but not integrated into sandbox
- **Solution**: Add osquery to sandbox Dockerfile

## Quick Start Commands

### Start Core Services
```bash
cd /Users/npow/code/agent_gauntlet
docker-compose -f docker/docker-compose.yml up -d postgres redis minio
```

### Start Cuckoo (if Docker available)
```bash
docker-compose -f docker/docker-compose.yml up -d cuckoo-api
curl http://localhost:8090/cuckoo/status
```

### Start Falco (Linux only)
```bash
# On Linux host only
docker-compose -f docker/docker-compose.yml up -d falco
docker logs claw-breaker-falco
```

## Current Workaround

For MVP testing, the system uses:
- **Simulated violations** instead of real Falco/osquery events
- **Mock sandbox execution** instead of Cuckoo (when Cuckoo unavailable)
- **Fallback attack templates** when Gemini API fails

This allows the MVP to work without full security tool setup.

## Next Steps for Full Setup

1. **Set up Linux environment** (for Falco)
2. **Configure Cuckoo analysis nodes** (VMs or containers)
3. **Integrate osquery into sandbox containers**
4. **Set up Zeek/Suricata** for network monitoring
5. **Configure Elastic DED** for ML-based detection

See `SECURITY_TOOLS_SETUP.md` for detailed instructions.
