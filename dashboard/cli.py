"""CLI log viewer for honeypot events."""

import sys
from datetime import datetime
from event_logging.logger import get_recent_events, get_events_by_ip, get_statistics


def format_timestamp(ts):
    """Format Unix timestamp to readable string."""
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')


def print_events(events, limit=None):
    """Print events in formatted table."""
    if not events:
        print("No events found.")
        return
    
    print("\n" + "="*80)
    print(f"{'ID':<6} {'IP':<18} {'Timestamp':<20} {'Protocol':<12} {'Payload Preview'}")
    print("="*80)
    
    for event in events[:limit] if limit else events:
        payload_preview = event['payload'][:30] if event['payload'] else "(empty)"
        if len(payload_preview) > 30:
            payload_preview += "..."
        
        print(f"{event['id']:<6} {event['ip']:<18} {format_timestamp(event['timestamp']):<20} "
              f"{event['protocol']:<12} {payload_preview}")
    
    print("="*80 + "\n")


def main():
    """Main CLI interface."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python -m dashboard.cli recent [limit]  - Show recent events")
        print("  python -m dashboard.cli ip <ip>         - Show events for IP")
        print("  python -m dashboard.cli stats           - Show statistics")
        return
    
    command = sys.argv[1].lower()
    
    if command == "recent":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        events = get_recent_events(limit)
        print(f"\n[*] Recent {len(events)} events:")
        print_events(events)
    
    elif command == "ip":
        if len(sys.argv) < 3:
            print("Error: IP address required")
            return
        ip = sys.argv[2]
        events = get_events_by_ip(ip)
        print(f"\n[*] Events for {ip}:")
        print_events(events)
    
    elif command == "stats":
        stats = get_statistics()
        print("\n" + "="*50)
        print("Honeypot Statistics")
        print("="*50)
        print(f"Total Events:     {stats['total_events']}")
        print(f"Unique IPs:       {stats['unique_ips']}")
        print(f"Recent Activity:  {stats['recent_activity']} (last hour)")
        print("="*50 + "\n")
    
    else:
        print(f"Unknown command: {command}")


if __name__ == '__main__':
    main()