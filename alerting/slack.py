"""Slack webhook integration for alerts."""

import json
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from honeypot.config import SLACK_WEBHOOK_URL


def send_slack_alert(alert_info):
    """
    Send alert to Slack via webhook.
    
    Args:
        alert_info (dict): Alert information dictionary
    """
    if not SLACK_WEBHOOK_URL or not REQUESTS_AVAILABLE:
        return
    
    try:
        message = f"🚨 *Honeypot Alert*\n\n"
        message += f"*IP Address:* {alert_info['ip']}\n"
        message += f"*Timestamp:* {alert_info['timestamp']}\n"
        message += f"*Reasons:*\n"
        
        for reason in alert_info['reasons']:
            message += f"  • {reason}\n"
        
        payload = {
            "text": message,
            "username": "Honeypot Alert",
            "icon_emoji": ":warning:"
        }
        
        response = requests.post(
            SLACK_WEBHOOK_URL,
            json=payload,
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"[+] Slack alert sent for {alert_info['ip']}")
        else:
            print(f"[-] Slack alert failed: {response.status_code}")
            
    except Exception as e:
        print(f"[-] Error sending Slack alert: {e}")