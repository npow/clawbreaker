# Sandbox container for skill execution
FROM node:20-slim

# Install osquery for system monitoring
# Note: osquery may not be available in all architectures, so we'll make it optional
RUN apt-get update && \
    apt-get install -y \
    curl \
    wget \
    tcpdump \
    netcat-openbsd \
    git \
    && rm -rf /var/lib/apt/lists/*

# Try to install osquery (optional - will continue if it fails)
RUN (curl -L https://pkg.osquery.io/deb/pubkey.gpg | apt-key add - 2>/dev/null || true) && \
    (echo "deb [arch=amd64] https://pkg.osquery.io/deb deb main" > /etc/apt/sources.list.d/osquery.list 2>/dev/null || true) && \
    (apt-get update && apt-get install -y osquery 2>/dev/null || echo "osquery not available, will use alternative monitoring") || \
    echo "osquery installation skipped - will use Docker exec for monitoring"

# Install OpenClaw runtime (when available)
# For now, we'll simulate with a basic Node.js environment
RUN npm install -g npm@latest

# Create sandbox user (non-root)
RUN useradd -m -s /bin/bash sandbox && \
    mkdir -p /home/sandbox/app /home/sandbox/logs && \
    chown -R sandbox:sandbox /home/sandbox

# Copy osquery config
COPY osquery.conf /etc/osquery/osquery.conf
COPY osquery.flags /etc/osquery/osquery.flags

# Set up osquery logging
RUN mkdir -p /var/log/osquery && \
    chown -R sandbox:sandbox /var/log/osquery

# Switch to sandbox user
USER sandbox
WORKDIR /home/sandbox/app

# Environment variables
ENV NODE_ENV=production
ENV SANDBOX_MODE=true
ENV OSQUERY_ENABLED=true

# Start script that runs osquery + skill execution
COPY entrypoint.sh /home/sandbox/entrypoint.sh
RUN chmod +x /home/sandbox/entrypoint.sh || true

# Switch back to root to set entrypoint
USER root
ENTRYPOINT ["/home/sandbox/entrypoint.sh"]
