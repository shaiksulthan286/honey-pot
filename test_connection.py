"""Test script to verify honeypot is running."""
import socket
import time

time.sleep(2)  # Wait for server to start

try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    result = s.connect_ex(('127.0.0.1', 2222))
    if result == 0:
        print("[+] SUCCESS: Honeypot is running and accepting connections on port 2222!")
        # Try to receive banner
        data = s.recv(1024)
        print(f"[+] Received banner: {data.decode('utf-8', errors='ignore')}")
        s.close()
    else:
        print(f"[-] Connection failed with error code: {result}")
        s.close()
except Exception as e:
    print(f"[-] Error: {e}")
