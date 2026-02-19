"""Event logging functions."""

import json
from datetime import datetime
from event_logging.db import get_db_connection, init_database


def log_event(event):
    """
    Log an event to the database.
    
    Args:
        event (dict): Event dictionary with ip, timestamp, payload, protocol
    """
    conn = get_db_connection()
    try:
        conn.execute(
            """INSERT INTO events (ip, timestamp, payload, protocol)
               VALUES (?, ?, ?, ?)""",
            (
                event.get('ip', 'unknown'),
                event.get('timestamp', 0),
                event.get('payload', ''),
                event.get('protocol', 'tcp/ssh')
            )
        )
        conn.commit()
    except Exception as e:
        print(f"[-] Logging error: {e}")
    finally:
        conn.close()


def get_recent_events(limit=50):
    """
    Get recent events from database.
    
    Args:
        limit (int): Maximum number of events to return
    
    Returns:
        list: List of event dictionaries
    """
    conn = get_db_connection()
    try:
        cursor = conn.execute(
            """SELECT * FROM events 
               ORDER BY timestamp DESC 
               LIMIT ?""",
            (limit,)
        )
        rows = cursor.fetchall()
        events = []
        for row in rows:
            events.append({
                'id': row['id'],
                'ip': row['ip'],
                'timestamp': row['timestamp'],
                'payload': row['payload'],
                'protocol': row['protocol'],
                'created_at': row['created_at']
            })
        return events
    except Exception as e:
        print(f"[-] Error fetching events: {e}")
        return []
    finally:
        conn.close()


def get_events_by_ip(ip, limit=100):
    """
    Get all events from a specific IP.
    
    Args:
        ip (str): IP address
        limit (int): Maximum number of events to return
    
    Returns:
        list: List of event dictionaries
    """
    conn = get_db_connection()
    try:
        cursor = conn.execute(
            """SELECT * FROM events 
               WHERE ip = ? 
               ORDER BY timestamp DESC 
               LIMIT ?""",
            (ip, limit)
        )
        rows = cursor.fetchall()
        events = []
        for row in rows:
            events.append({
                'id': row['id'],
                'ip': row['ip'],
                'timestamp': row['timestamp'],
                'payload': row['payload'],
                'protocol': row['protocol'],
                'created_at': row['created_at']
            })
        return events
    except Exception as e:
        print(f"[-] Error fetching events by IP: {e}")
        return []
    finally:
        conn.close()


def get_statistics():
    """
    Get honeypot statistics.
    
    Returns:
        dict: Statistics dictionary
    """
    conn = get_db_connection()
    try:
        # Total events
        total = conn.execute("SELECT COUNT(*) as count FROM events").fetchone()['count']
        
        # Unique IPs
        unique_ips = conn.execute("SELECT COUNT(DISTINCT ip) as count FROM events").fetchone()['count']
        
        # Recent activity (last hour)
        import time
        one_hour_ago = int(time.time()) - 3600
        recent = conn.execute(
            "SELECT COUNT(*) as count FROM events WHERE timestamp > ?",
            (one_hour_ago,)
        ).fetchone()['count']
        
        return {
            'total_events': total,
            'unique_ips': unique_ips,
            'recent_activity': recent
        }
    except Exception as e:
        print(f"[-] Error fetching statistics: {e}")
        return {'total_events': 0, 'unique_ips': 0, 'recent_activity': 0}
    finally:
        conn.close()


# Initialize database on import
init_database()
