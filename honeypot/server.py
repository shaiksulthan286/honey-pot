"""Main honeypot server using asyncio."""

import asyncio
import signal
import sys
from honeypot.config import HONEYPOT_HOST, HONEYPOT_PORT
from honeypot.protocol_handler import ProtocolHandler
from event_logging.logger import log_event
from alerting.alert_manager import AlertManager


class HoneypotServer:
    """Main honeypot server class."""
    
    def __init__(self):
        self.handler = ProtocolHandler()
        self.alert_manager = AlertManager()
        self.running = False
    
    async def handle_client(self, reader, writer):
        """Handle individual client connection."""
        try:
            # Process connection through protocol handler
            event = await self.handler.handle_connection(reader, writer)
            
            # Log the event
            log_event(event)
            
            # Check for alerts
            await self.alert_manager.check_and_alert(event)
            
            print(f"[+] Connection from {event['ip']} logged")
            
        except Exception as e:
            print(f"[-] Error handling client: {e}")
    
    async def start_server(self):
        """Start the honeypot server."""
        server = await asyncio.start_server(
            self.handle_client,
            HONEYPOT_HOST,
            HONEYPOT_PORT
        )
        
        addr = server.sockets[0].getsockname()
        print(f"[*] Honeypot listening on {addr[0]}:{addr[1]}")
        print(f"[*] Waiting for connections...")
        
        self.running = True
        
        async with server:
            await server.serve_forever()
    
    def run(self):
        """Run the server with signal handling."""
        def signal_handler(sig, frame):
            print("\n[*] Shutting down honeypot...")
            self.running = False
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            asyncio.run(self.start_server())
        except KeyboardInterrupt:
            print("\n[*] Shutting down honeypot...")
        except Exception as e:
            print(f"[-] Server error: {e}")


if __name__ == "__main__":
    server = HoneypotServer()
    server.run()