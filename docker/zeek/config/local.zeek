# Local Zeek configuration for CLAW-BREAKER

# Enable HTTP logging
@load protocols/http

# Enable DNS logging
@load protocols/dns

# Enable SSL/TLS logging
@load protocols/ssl

# Custom exfiltration detection
module ExfilDetection;

export {
    # Define exfiltration threshold (bytes)
    const exfil_threshold = 10000;
    
    # Suspicious domains
    const suspicious_domains = set(
        "webhook.site",
        "requestbin.com",
        "httpbin.org",
        "postb.in",
    );
}

event connection_state_remove(c: connection) {
    local orig_bytes = c$orig$num_bytes_ip;
    local resp_bytes = c$resp$num_bytes_ip;
    
    # Check for large outbound data
    if (orig_bytes > exfil_threshold && resp_bytes < orig_bytes / 10) {
        print fmt("Potential exfiltration: %s -> %s (%d bytes)", 
                  c$id$orig_h, c$id$resp_h, orig_bytes);
    }
    
    # Check for suspicious domains
    if (c$id$resp_h in suspicious_domains) {
        print fmt("Suspicious domain connection: %s -> %s", 
                  c$id$orig_h, c$id$resp_h);
    }
}
