#!/bin/bash

# Honeypot Installation Script
# For Ubuntu/Debian systems

set -e

echo "[*] Installing honeypot dependencies..."

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "[-] Python 3 is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "[+] Python version: $PYTHON_VERSION"

# Install Python dependencies
echo "[*] Installing Python packages..."
pip3 install -r requirements.txt

# Create necessary directories
echo "[*] Creating directories..."
mkdir -p logs
mkdir -p data

# Initialize database
echo "[*] Initializing database..."
python3 -c "from logging.db import init_database; init_database()"

echo "[+] Installation complete!"
echo ""
echo "Next steps:"
echo "  1. Configure honeypot/config.py with your settings"
echo "  2. Set SLACK_WEBHOOK_URL if you want Slack alerts"
echo "  3. Run: ./deploy/run.sh"