# Falco in Docker - Setup Guide

## Can Falco Run in Docker?

**YES!** Falco CAN run in Docker, but with important caveats:

### ✅ Works On:
- **Linux host** with Docker (native or Docker Engine)
- **Linux VMs** (AWS EC2, GCP Compute Engine, Azure VM)
- **Linux containers** on Linux hosts

### ❌ Limited On:
- **macOS Docker Desktop** - Limited kernel access, syscall monitoring restricted
- **Windows Docker Desktop** - No kernel access for syscall monitoring

## Why Falco Needs Linux Kernel

Falco monitors Linux syscalls at the kernel level using:
- **eBPF** (Extended Berkeley Packet Filter) - requires Linux kernel 4.14+
- **Kernel module** - requires kernel module loading capability
- **Direct syscall access** - needs `/proc`, `/sys`, `/dev` access

macOS Docker Desktop runs containers in a Linux VM, but:
- Limited syscall visibility
- eBPF may not work properly
- Kernel module loading restricted

## Solutions

### Option 1: Run on Linux Host (Recommended)

```bash
# On Linux host
docker run --rm -it \
  --name falco \
  --privileged \
  -v /sys/kernel/tracing:/sys/kernel/tracing:ro \
  -v /var/run/docker.sock:/host/var/run/docker.sock \
  -v /proc:/host/proc:ro \
  -v /etc:/host/etc:ro \
  -v $(pwd)/docker/falco/rules:/etc/falco/rules.d:ro \
  falcosecurity/falco:latest
```

### Option 2: Use Linux VM/Cloud Instance

- AWS EC2 Linux instance
- GCP Compute Engine
- Azure Linux VM
- Local Linux VM (VirtualBox, VMware)

### Option 3: Use Falco Cloud (SaaS)

- Falco Cloud (if available)
- AWS Security Hub integration
- GCP Security Command Center

### Option 4: Skip Falco for Local Dev (Not Recommended)

Only if you're okay with simulated violations for local testing.

## Testing Falco in Docker

```bash
# Start Falco
docker-compose -f docker/docker-compose.yml up -d falco

# Check if running
docker logs claw-breaker-falco

# Test detection (in another terminal)
docker exec <sandbox-container> curl https://evil.com
# Should trigger Falco alert

# Check Falco events
docker exec claw-breaker-falco falco --list-events
```

## Verification

```bash
# Check Falco can see syscalls
docker exec claw-breaker-falco falco --version

# Test rule loading
docker exec claw-breaker-falco falco --validate-rules /etc/falco/rules.d/claw-breaker-rules.yaml

# Monitor events
docker logs -f claw-breaker-falco
```

## For macOS Development

If you're on macOS and need Falco:

1. **Use Linux VM** (recommended)
   ```bash
   # Install Multipass or UTM
   multipass launch --name falco-host
   multipass shell falco-host
   # Then run Falco inside VM
   ```

2. **Use Remote Linux Host**
   - SSH to Linux server
   - Run Falco there
   - Connect via gRPC

3. **Use Cloud Instance**
   - Spin up Linux VM in cloud
   - Run Falco there
   - Point CLAW-BREAKER to remote Falco

## Production Setup

For production, Falco should run:
- On Linux host (not in container) OR
- In privileged container on Linux host
- With proper kernel access
- With custom rules loaded
- With gRPC output enabled

## References

- Falco Docker Guide: https://falco.org/docs/getting-started/falco-docker-quickstart/
- Falco Requirements: https://falco.org/docs/getting-started/requirements/
- eBPF Support: https://falco.org/docs/getting-started/installation/#ebpf
