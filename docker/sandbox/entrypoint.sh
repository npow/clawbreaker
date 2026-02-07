#!/bin/bash
# Entrypoint for sandbox container
# Runs osquery in background if available, then executes the skill

set -e

# Start osquery daemon in background (if available)
if command -v osqueryd > /dev/null 2>&1; then
    echo "Starting osquery daemon..."
    osqueryd \
        --config_path=/etc/osquery/osquery.conf \
        --flagfile=/etc/osquery/osquery.flags \
        --database_path=/var/osquery/osquery.db \
        --logger_path=/var/log/osquery \
        --pidfile=/tmp/osqueryd.pid \
        --daemonize 2>/dev/null || echo "osquery start failed, continuing without it"
    
    # Wait for osquery to start
    sleep 2
    
    # Check if osquery is running
    if ! pgrep -f osqueryd > /dev/null; then
        echo "Warning: osquery not running, will use alternative monitoring"
    fi
else
    echo "osquery not available, using alternative monitoring"
fi

# Execute the skill (passed as command)
echo "Executing skill..."
exec "$@"
