"""Email alerting via SMTP."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from honeypot.config import (
    EMAIL_ENABLED, EMAIL_SMTP_SERVER, EMAIL_SMTP_PORT,
    EMAIL_FROM, EMAIL_TO, EMAIL_PASSWORD
)


def send_email_alert(alert_info):
    """
    Send alert via email.
    
    Args:
        alert_info (dict): Alert information dictionary
    """
    if not EMAIL_ENABLED or not EMAIL_FROM or not EMAIL_TO:
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_FROM
        msg['To'] = EMAIL_TO
        msg['Subject'] = f"Honeypot Alert - {alert_info['ip']}"
        
        body = "Honeypot Alert\n\n"
        body += f"IP Address: {alert_info['ip']}\n"
        body += f"Timestamp: {alert_info['timestamp']}\n"
        body += f"Reasons:\n"
        
        for reason in alert_info['reasons']:
            body += f"  - {reason}\n"
        
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(EMAIL_SMTP_SERVER, EMAIL_SMTP_PORT)
        server.starttls()
        server.login(EMAIL_FROM, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"[+] Email alert sent for {alert_info['ip']}")
        
    except Exception as e:
        print(f"[-] Error sending email alert: {e}")