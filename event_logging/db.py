"""Database connection and initialization."""

import sqlite3
import os
from honeypot.config import DB_PATH


def get_db_connection():
    """
    Get SQLite database connection.
    
    Returns:
        sqlite3.Connection: Database connection
    """
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database schema."""
    schema_path = os.path.join(os.path.dirname(__file__), "schemas.sql")
    
    with open(schema_path, 'r') as f:
        schema = f.read()
    
    conn = get_db_connection()
    try:
        conn.executescript(schema)
        conn.commit()
        print(f"[+] Database initialized: {DB_PATH}")
    except Exception as e:
        print(f"[-] Database initialization error: {e}")
    finally:
        conn.close()
