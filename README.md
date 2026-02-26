# Simple SSH/TCP Honeypot (LAB ONLY)

> **LAB-ONLY / EDUCATIONAL USE**  
> This project is a lightweight SSH/TCP honeypot for learning and lab environments only.  
> Do **not** deploy on production networks or systems you do not own or administer.

---

## Overview

This project is a small, self-contained honeypot that:

- Listens on a configurable TCP port (default: **2222**) and presents a fake SSH banner (`SSH-2.0-OpenSSH_7.4`).
- Captures connection metadata (IP, timestamp, payload, protocol).
- Logs events into a local **SQLite** database.
- Applies simple **detection rules** (repeated connections, suspicious keywords).
- Can send **Slack/email alerts** (Slack disabled here due to local `requests` issues).
- Exposes a **Flask dashboard** and **CLI tools** to inspect activity.

Designed to be easy to read, extend, and run locally without Docker or cloud services.

---

## Project Structure

```text
simple_honeypot/
├── honeypot/
│   ├── server.py              # asyncio TCP honeypot server
│   ├── protocol_handler.py    # fake SSH banner + input capture
│   ├── config.py              # configuration (ports, alerts, DB path)
│   └── __init__.py
│
├── event_logging/
│   ├── db.py                  # SQLite connection & schema loading
│   ├── logger.py              # log_event(), get_recent_events(), get_events_by_ip()
│   ├── schemas.sql            # events table schema
│   └── __init__.py
│
├── alerting/
│   ├── alert_manager.py       # main alert controller
│   ├── rules.py               # detection rules
│   ├── slack.py               # Slack webhook integration (fails open if requests broken)
│   ├── email_alerts.py        # SMTP email alerts (optional)
│   └── __init__.py
│
├── dashboard/
│   ├── web.py                 # Flask dashboard
│   ├── cli.py                 # CLI log viewer
│   └── templates/
│       └── index.html
│
├── deploy/                    # optional deployment helpers (if present)
│   ├── install.sh
│   ├── run.sh
│   └── honeypot.service
│
├── test_connection.py         # local test helper for honeypot port
├── requirements.txt
└── honeypot.db                # SQLite DB (auto-created)
```

> Note: The original `logging/` package was renamed to `event_logging/` to avoid clashing with Python’s standard `logging` module.

---

## Core Workflow

### 1. Honeypot Data Flow

1. **Network connection** hits `HONEYPOT_PORT` (default `2222`).
2. `honeypot.server.HoneypotServer` (asyncio server) accepts the TCP connection.
3. `honeypot.protocol_handler.ProtocolHandler`:
   - Sends **fake SSH banner**.
   - Reads incoming data (usernames, passwords, commands, etc.).
   - Builds an **event dict**:

   ```python
   {
       "ip": "x.x.x.x",
       "timestamp": <unix_epoch>,
       "payload": "raw data",
       "protocol": "tcp/ssh",
   }
   ```

4. `event_logging.logger.log_event(event)` writes to **SQLite** (`honeypot.db`).
5. `alerting.alert_manager.AlertManager`:
   - Runs `alerting.rules.evaluate_event(event)`:
     - **Repeated IP rule**: `MAX_CONNECTIONS_PER_IP` threshold.
     - **Keyword rule**: payload contains any of `ALERT_KEYWORDS` (e.g. `root`, `admin`, `password`).
   - If triggered, sends notifications via:
     - `alerting.slack.send_slack_alert()` (no-op if Slack/requests not available).
     - `alerting.email_alerts.send_email_alert()` (optional; off by default).
6. Dashboard and CLI read from the same DB and show events and statistics.

---

## Setup

### Prerequisites

- **OS:** Tested on Windows and Linux (Ubuntu/Debian) locally.
- **Python:** 3.8+ (3.11/3.13 also fine).
- **No Docker / No cloud** required.

### 1. Clone the Repository

```bash
git clone <your-repo-url>.git
cd simple_honeypot
```

### 2. Install Python Dependencies

If `pip` works correctly:

```bash
python -m pip install -r requirements.txt
```

If you experience issues with `requests` (as seen on some environments), you can still run the honeypot: the code is defensive and will **silently disable Slack alerts** if `requests` cannot be imported.

### 3. Initialize the Database

The DB is created automatically when the logging module imports, but you can force initialization:

```bash
python -c "from event_logging.db import init_database; init_database()"
```

This creates `honeypot.db` with the `events` table and necessary indexes.

---

## Configuration

All main configuration is in `honeypot/config.py`:

- **Network & protocol:**
  - `HONEYPOT_HOST = "0.0.0.0"`
  - `HONEYPOT_PORT = 2222`
  - `SSH_BANNER = "SSH-2.0-OpenSSH_7.4\r\n"`

- **Database:**
  - `DB_PATH = "honeypot.db"`

- **Alerting:**
  - `SLACK_WEBHOOK_URL = ""` (empty = disabled)
  - `EMAIL_ENABLED = False` (set `True` to enable)
  - `EMAIL_SMTP_SERVER`, `EMAIL_SMTP_PORT`, `EMAIL_FROM`, `EMAIL_TO`, `EMAIL_PASSWORD`

- **Detection rules:**
  - `MAX_CONNECTIONS_PER_IP = 5`
  - `ALERT_KEYWORDS = ["root", "admin", "password", "login", "passwd"]`

---

## Running the Honeypot

From the project root (`simple_honeypot`):

```bash
python -m honeypot.server
```

You should see output similar to:

```text
[+] Database initialized: honeypot.db
[*] Honeypot listening on 0.0.0.0:2222
[*] Waiting for connections...
```

The server will continue running until you stop it (Ctrl+C).

---

## Testing

### 1. Basic Connectivity Test (included script)

There is a helper script to confirm that the honeypot is **listening** and serving the **SSH banner**:

```bash
python test_connection.py
```

Expected output:

```text
[+] SUCCESS: Honeypot is running and accepting connections on port 2222!
[+] Received banner: SSH-2.0-OpenSSH_7.4
```

### 2. Manual SSH/Telnet Test

From a separate terminal or host:

```bash
# SSH (will fail to authenticate, but generate logs)
ssh -p 2222 someuser@localhost

# or Telnet
telnet localhost 2222
```

You should see:
- The fake SSH banner.
- Event logged in `honeypot.db` and visible in the CLI/dashboard.

### 3. Verify Logging and Stats (CLI)

Use the CLI tool:

```bash
# Show stats (total events, unique IPs, recent activity)
python -m dashboard.cli stats

# Show recent events (e.g., last 20)
python -m dashboard.cli recent 20

# Show events for a specific IP
python -m dashboard.cli ip 127.0.0.1
```

Sample `stats` output:

```text
[+] Database initialized: honeypot.db

==================================================
Honeypot Statistics
==================================================
Total Events:     1
Unique IPs:       1
Recent Activity:  1 (last hour)
==================================================
```

### 4. Web Dashboard

Start the dashboard:

```bash
python -m dashboard.web
```

Then open:

- `http://127.0.0.1:5000`

Features:

- Summary cards (total events, unique IPs, recent activity).
- Auto-refreshing table of recent events (IP, timestamp, protocol, payload snippet).

---

## Alerting Workflow

### Detection Rules

Implemented in `alerting/rules.py`:

- **Repeated connections:**
  - If number of stored events for a given IP exceeds `MAX_CONNECTIONS_PER_IP`, an alert is triggered.

- **Keyword-based detection:**
  - If captured payload contains any keyword from `ALERT_KEYWORDS`, an alert is triggered.

Both conditions can trigger simultaneously, and their reasons are aggregated.

### Alert Delivery

Handled by `alerting.alert_manager.AlertManager`:

1. Evaluates event against rules.
2. Applies **per-IP rate limiting** (1 alert per 5 minutes per IP).
3. If alert is triggered:
   - Calls `alerting.slack.send_slack_alert(alert_info)`:
     - Skips if `SLACK_WEBHOOK_URL` is empty or `requests` can’t be imported.
   - Calls `alerting.email_alerts.send_email_alert(alert_info)` if `EMAIL_ENABLED` is `True` and config is set.

> Because of a local `requests` installation issue (ImportError / circular import), Slack alerts are gracefully **disabled**, but logging and everything else still works.

---

## Stopping the Honeypot

If you started it in the foreground:

- Use **Ctrl+C** in the terminal where it’s running.

If you started it via system tools or another process manager, stop the corresponding Python process (or the systemd service, if using `honeypot.service` on Linux).

Example (PowerShell):

```powershell
Get-Process python
Stop-Process -Id <PID> -Force
```

---

## Pushing to GitHub

Once you add this `README.md`:

```bash
git add README.md
git commit -m "Add honeypot workflow and testing README"
git push origin <your-branch>
```

---

## Security & Legal Notice

- This project is for **education and lab experimentation only**.
- Do not expose it on networks you do not control or have explicit permission to monitor.
- Always follow your local laws, institutional policies, and best practices for security monitoring.

Use responsibly.
