"""Protocol handler for fake SSH interactions."""

import asyncio
from honeypot.config import SSH_BANNER


class ProtocolHandler:
    """Handles fake SSH protocol interactions."""
    
    def __init__(self):
        self.banner = SSH_BANNER.encode()
    
    async def handle_connection(self, reader, writer):
        """
        Handle incoming connection with fake SSH banner and capture data.
        
        Args:
            reader: asyncio StreamReader
            writer: asyncio StreamWriter
        
        Returns:
            dict: Event data with IP, timestamp, and payload
        """
        import time
        
        # Get client address
        client_addr = writer.get_extra_info('peername')
        ip = client_addr[0] if client_addr else "unknown"
        
        # Send fake SSH banner
        writer.write(self.banner)
        await writer.drain()
        
        # Capture incoming data
        payload_parts = []
        start_time = time.time()
        
        try:
            # Wait for data with timeout
            while True:
                try:
                    data = await asyncio.wait_for(reader.read(1024), timeout=5.0)
                    if not data:
                        break
                    payload_parts.append(data.decode('utf-8', errors='ignore'))
                    
                    # Send fake response to keep connection alive
                    fake_response = "Permission denied (publickey).\r\n"
                    writer.write(fake_response.encode())
                    await writer.drain()
                    
                except asyncio.TimeoutError:
                    break
                except Exception as e:
                    break
                    
        except Exception as e:
            pass
        finally:
            try:
                writer.close()
                await writer.wait_closed()
            except:
                pass
        
        # Build event
        payload = "".join(payload_parts) if payload_parts else ""
        
        event = {
            "ip": ip,
            "timestamp": int(time.time()),
            "payload": payload,
            "protocol": "tcp/ssh"
        }
        
        return event