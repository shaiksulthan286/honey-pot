# Deployment Guide

## Quick Start

1. Install dependencies:
   chmod +x deploy/install.sh
   ./deploy/install.sh
   2. Configure settings in `honeypot/config.py`

3. Run the honeypot:sh
   chmod +x deploy/run.sh
   ./deploy/run.sh
   ## Systemd Service (Optional)

To run as a system service:

1. Copy service file:
   sudo cp deploy/honeypot.service /etc/systemd/system/
   
2. Update paths in service file to match your installation

3. Enable and start:
   sudo systemctl daemon-reload
   sudo systemctl enable honeypot
   sudo systemctl start honeypot
   4. Check status:
   sudo systemctl status honeypot
   ## Dashboard

Start the web dashboard:
python3 -m dashboard.webThen open: http://127.0.0.1:5000

## CLI Viewer

View logs from command line:ash
python3 -m dashboard.cli recent 20
python3 -m dashboard.cli ip 192.168.1.100
python3 -m dashboard.cli stats