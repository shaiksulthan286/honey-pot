"""Detection rules for honeypot alerts."""

from honeypot.config import MAX_CONNECTIONS_PER_IP, ALERT_KEYWORDS
from event_logging.logger import get_events_by_ip


def check_repeated_connections(ip):
    """
    Check if IP has made repeated connections.
    
    Args:
        ip (str): IP address to check
    
    Returns:
        bool: True if suspicious, False otherwise
    """
    events = get_events_by_ip(ip, limit=MAX_CONNECTIONS_PER_IP + 1)
    return len(events) > MAX_CONNECTIONS_PER_IP


def check_keywords(payload):
    """
    Check if payload contains suspicious keywords.
    
    Args:
        payload (str): Payload string to check
    
    Returns:
        list: List of matched keywords
    """
    if not payload:
        return []
    
    payload_lower = payload.lower()
    matched = []
    
    for keyword in ALERT_KEYWORDS:
        if keyword.lower() in payload_lower:
            matched.append(keyword)
    
    return matched


def evaluate_event(event):
    """
    Evaluate event against all detection rules.
    
    Args:
        event (dict): Event dictionary
    
    Returns:
        dict: Alert information with 'triggered' bool and 'reasons' list
    """
    triggered = False
    reasons = []
    
    # Check repeated connections
    if check_repeated_connections(event['ip']):
        triggered = True
        reasons.append(f"Repeated connections from {event['ip']}")
    
    # Check keywords
    keywords = check_keywords(event.get('payload', ''))
    if keywords:
        triggered = True
        reasons.append(f"Suspicious keywords detected: {', '.join(keywords)}")
    
    return {
        'triggered': triggered,
        'reasons': reasons,
        'ip': event['ip'],
        'timestamp': event['timestamp']
    }