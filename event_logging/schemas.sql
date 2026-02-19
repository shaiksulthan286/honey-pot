-- SQLite schema for honeypot events

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    payload TEXT,
    protocol TEXT DEFAULT 'tcp/ssh',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_ip ON events(ip);
CREATE INDEX IF NOT EXISTS idx_timestamp ON events(timestamp);
