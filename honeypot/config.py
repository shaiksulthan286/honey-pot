"""Configuration settings for the honeypot."""

# Server Configuration
HONEYPOT_HOST = "0.0.0.0"
HONEYPOT_PORT = 2222

# SSH Banner
SSH_BANNER = "SSH-2.0-OpenSSH_7.4\r\n"

# Database Configuration
DB_PATH = "honeypot.db"

# Alerting Configuration
SLACK_WEBHOOK_URL = ""  # Set your Slack webhook URL here
EMAIL_ENABLED = False
EMAIL_SMTP_SERVER = "smtp.gmail.com"
EMAIL_SMTP_PORT = 587
EMAIL_FROM = ""
EMAIL_TO = ""
EMAIL_PASSWORD = ""

# Alert Rules
MAX_CONNECTIONS_PER_IP = 5  # Alert if IP connects more than this
ALERT_KEYWORDS = ["root", "admin", "password", "login", "passwd"]