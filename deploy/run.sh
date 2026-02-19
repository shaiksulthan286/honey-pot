#!/bin/bash

# Honeypot Startup Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

echo "[*] Starting honeypot server..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "[-] Python 3 is required but not installed."
    exit 1
fi

# Initialize database if needed
python3 -c "from logging.db import init_database; init_database()" 2>/dev/null || true

# Start the honeypot
python3 -m honeypot.server