"""Main alert manager for processing and sending alerts."""

from alerting.rules import evaluate_event
from alerting.slack import send_slack_alert
from alerting.email_alerts import send_email_alert


class AlertManager:
    """Manages alert detection and notification."""
    
    def __init__(self):
        self.alert_history = {}  # Track recent alerts to avoid spam
    
    async def check_and_alert(self, event):
        """
        Check event against rules and send alerts if triggered.
        
        Args:
            event (dict): Event dictionary
        """
        # Evaluate event against rules
        alert_info = evaluate_event(event)
        
        if alert_info['triggered']:
            # Check if we've recently alerted for this IP
            ip = alert_info['ip']
            import time
            current_time = time.time()
            
            # Rate limit: only alert once per IP per 5 minutes
            if ip in self.alert_history:
                last_alert = self.alert_history[ip]
                if current_time - last_alert < 300:  # 5 minutes
                    return
            
            self.alert_history[ip] = current_time
            
            # Send alerts
            print(f"[!] ALERT: {', '.join(alert_info['reasons'])}")
            send_slack_alert(alert_info)
            send_email_alert(alert_info)