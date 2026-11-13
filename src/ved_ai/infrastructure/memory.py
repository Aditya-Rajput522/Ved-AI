"""Small local persistent memory store with secret-safe writes."""

from __future__ import annotations

import re
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

_SECRET = re.compile(r"(?i)(api[_-]?key|token|password|secret|otp)\s*[:=]\s*\S+")


class MemoryStore:
    def __init__(self, path=None):
        self.path = Path(path or r"D:\Ved-AI\hermes-data\memory.db")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY, key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL, category TEXT NOT NULL DEFAULT 'general',
                updated_at TEXT NOT NULL)""")

    def _connect(self):
        return sqlite3.connect(self.path)

    @staticmethod
    def _safe(value):
        cleaned = _SECRET.sub(r"\1=[REDACTED]", str(value)).strip()
        if "[REDACTED]" in cleaned:
            raise ValueError("Sensitive credentials cannot be stored as memory.")
        return cleaned

    def save(self, key, value, category="general"):
        key = self._safe(key)
        value = self._safe(value)
        now = datetime.now(UTC).isoformat()
        with self._connect() as db:
            db.execute(
                "INSERT INTO memories(key,value,category,updated_at) VALUES(?,?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value, category=excluded.category, updated_at=excluded.updated_at",
                (key, value, self._safe(category), now),
            )

    def get(self, key):
        with self._connect() as db:
            row = db.execute(
                "SELECT key,value,category,updated_at FROM memories WHERE key=?", (key,)
            ).fetchone()
        return dict(zip(("key", "value", "category", "updated_at"), row)) if row else None

    def search(self, query, limit=10):
        pattern = f"%{self._safe(query)}%"
        with self._connect() as db:
            rows = db.execute(
                "SELECT key,value,category,updated_at FROM memories WHERE key LIKE ? OR value LIKE ? ORDER BY updated_at DESC LIMIT ?",
                (pattern, pattern, limit),
            ).fetchall()
        return [dict(zip(("key", "value", "category", "updated_at"), row)) for row in rows]

    def delete(self, key):
        with self._connect() as db:
            return db.execute("DELETE FROM memories WHERE key=?", (key,)).rowcount > 0
