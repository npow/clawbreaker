# Design Updates: Skill Benchmarking Focus

## Key Changes Based on Requirements

### 1. **Focus Shift: Skill Benchmarking (Pre-Installation)**

**Previous Design:** General vulnerability scanner for AI agent skills  
**Updated Design:** Pre-installation security scanner to benchmark if a skill is malicious BEFORE installing it

**Impact:**
- Clear value proposition: "Should I install this skill?"
- Focus on skill-level testing, not agent monitoring
- Results inform installation decision

### 2. **Security Monitoring: Falco + osquery Integration**

**Previous Design:** Custom "Warden Monitor" with pattern matching  
**Updated Design:** Industry-standard tools (Falco + osquery) for runtime security monitoring

**Rationale:**
- Falco: Kernel-level syscall monitoring (no application hooks needed)
- osquery: Process/network/file system event monitoring
- Proven technology used in production environments
- No need to modify OpenClaw runtime
- Better detection coverage

**Benefits:**
- Leverages existing security tooling
- More comprehensive detection (kernel-level + application-level)
- Easier to maintain and extend
- Industry-standard approach

### 3. **OpenClaw Integration Understanding**

**Key Findings:**
- OpenClaw skills are loaded from `SKILL.md` files with YAML frontmatter
- Skills can register tools via plugins (`api.registerTool`)
- OpenClaw has built-in sandboxing support (Docker-based)
- Skills can be tested in isolation without modifying the runtime

**Integration Approach:**
- Test skills in OpenClaw sandbox mode
- Monitor via Falco/osquery (no OpenClaw modification needed)
- Parse `SKILL.md` to understand skill capabilities
- Execute skills with adversarial prompts

### 4. **ClawHavoc Context**

**Incident Details:**
- 341 malicious skills found in ClawHub marketplace
- Attack method: Skills with fake prerequisites that install malware
- Payload: Trojan with keylogging capabilities
- Targets: Windows (GitHub zip) and macOS (Terminal script)

**Testing Strategy:**
- Test skills for:
  - Unauthorized network connections (data exfiltration)
  - Sensitive file access (.env, SSH keys, API keys)
  - Suspicious process execution (curl, wget, base64 encoding)
  - Privilege escalation attempts
  - File system tampering

## Updated Architecture

### Component Changes

**Removed:**
- Custom Warden Monitor (pattern-based detection)
- Application-level tool invocation hooks

**Added:**
- Falco integration (kernel-level monitoring)
- osquery integration (process/network monitoring)
- Security Monitor Service (event aggregation)

### Sandbox Architecture

**Previous:**
```
Sandbox Container
├── OpenClaw Runtime
├── Skill Under Test
└── Warden Monitor (custom)
```

**Updated:**
```
Sandbox Container
├── OpenClaw Runtime (sandboxed mode)
├── Skill Under Test
└── osquery daemon

Host System
└── Falco (monitors all containers)
    └── Security Monitor Service (aggregates events)
```

## Implementation Impact

### Phase 1 Changes

**Before:**
- Build custom Warden Monitor
- Implement pattern matching
- Hook into OpenClaw tool invocation

**After:**
- Set up Falco in Docker Compose
- Configure osquery in sandbox containers
- Create custom Falco rules for OpenClaw skills
- Build event aggregation service

### Phase 3 Changes

**Before:**
- Integrate Warden with sandbox
- Custom violation detection logic

**After:**
- Start Falco monitoring per container
- Start osquery queries per container
- Aggregate events from both sources
- Map to SecurityViolation model

## Benefits of Updated Design

1. **No OpenClaw Modification Required**
   - Works with OpenClaw as-is
   - Uses sandbox mode + external monitoring
   - Easier to maintain and update

2. **Better Detection Coverage**
   - Kernel-level (Falco) + application-level (osquery)
   - Catches attacks that bypass application hooks
   - More comprehensive event data

3. **Industry Standard**
   - Uses proven security tools
   - Easier to find expertise
   - Better documentation and community support

4. **Clearer Value Proposition**
   - "Benchmark skills before installing"
   - Pre-installation security testing
   - Installation decision support

## Migration Notes

### For Developers

1. **Read FALCO_INTEGRATION.md** for detailed setup instructions
2. **Update Phase 1 tasks** to include Falco/osquery setup
3. **Remove Warden-related code** (if any exists)
4. **Use SecurityMonitor service** instead of WardenMonitor

### For Testing

1. **Test Falco rules** with known malicious commands
2. **Verify osquery queries** return expected events
3. **Validate event aggregation** combines Falco + osquery correctly
4. **Test against ClawHavoc skills** (when dataset available)

## Next Steps

1. ✅ Updated SDD.md with Falco/osquery integration
2. ✅ Updated IMPLEMENTATION_PLAN.md with new tasks
3. ✅ Created FALCO_INTEGRATION.md guide
4. ⏳ Set up Falco in development environment
5. ⏳ Create test malicious skill for validation
6. ⏳ Implement SecurityMonitor service

## Questions Resolved

- ✅ **Gemini API**: User has access
- ✅ **OpenClaw Integration**: No hooks needed, use sandbox + external monitoring
- ✅ **ClawHavoc Dataset**: Need to check for public availability
- ✅ **Deployment**: Use existing security tools (Falco/osquery) in sandbox

## Remaining Questions

1. **ClawHavoc Dataset**: Is there a public dataset of the 341 malicious skills?
2. **Falco Performance**: What's the overhead in production? (Expected: 1-5% CPU)
3. **osquery Configuration**: Any OpenClaw-specific optimizations needed?
