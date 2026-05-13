"""
Persistent memory — SQLite-backed, shared across roles.

一人AI公司 needs cross-session memory so agents remember:
- Client preferences and project history
- Technical decisions and conventions
- Lessons learned from past tasks
"""

import json
import os
import sqlite3
import threading
from datetime import datetime
from pathlib import Path


class PersistentMemory:
    """SQLite-backed memory shared across all company agents."""

    def __init__(self, db_path: str = None):
        home = Path.home()
        self.db_path = db_path or str(home / ".one-person-ai-company" / "memory.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._local = threading.local()
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self._local.conn = sqlite3.connect(self.db_path)
            self._local.conn.row_factory = sqlite3.Row
            self._local.conn.execute("PRAGMA journal_mode=WAL")
        return self._local.conn

    def _init_db(self):
        conn = self._get_conn()
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL DEFAULT 'general',
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now')),
                UNIQUE(category, key)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                agent_role TEXT NOT NULL,
                request TEXT NOT NULL,
                result TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT (datetime('now')),
                completed_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                content TEXT NOT NULL,
                source_agent TEXT,
                tags TEXT DEFAULT '[]',
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_memories_cat ON memories(category)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_agent ON tasks(agent_role)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_topic ON knowledge(topic)")
        conn.commit()

    def save(self, category: str, key: str, value: str):
        conn = self._get_conn()
        conn.execute(
            """INSERT INTO memories (category, key, value, updated_at)
               VALUES (?, ?, ?, datetime('now'))
               ON CONFLICT(category, key) DO UPDATE SET value=excluded.value, updated_at=datetime('now')""",
            (category, key, value),
        )
        conn.commit()

    def get(self, category: str, key: str):  # -> Optional[str]
        conn = self._get_conn()
        row = conn.execute(
            "SELECT value FROM memories WHERE category=? AND key=?", (category, key)
        ).fetchone()
        return row["value"] if row else None

    def get_all(self, category: str = None) -> dict:
        conn = self._get_conn()
        if category:
            rows = conn.execute(
                "SELECT key, value FROM memories WHERE category=?", (category,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT category, key, value FROM memories").fetchall()
        return {f"{r['category']}:{r['key']}" if 'category' in r.keys() else r['key']: r['value'] for r in rows}

    def search(self, query: str, limit: int = 10) -> list[dict]:
        conn = self._get_conn()
        rows = conn.execute(
            """SELECT category, key, value FROM memories
               WHERE key LIKE ? OR value LIKE ?
               LIMIT ?""",
            (f"%{query}%", f"%{query}%", limit),
        ).fetchall()
        return [dict(r) for r in rows]

    def save_task(self, task_id: str, agent_role: str, request: str, status: str = "pending"):
        conn = self._get_conn()
        conn.execute(
            "INSERT OR REPLACE INTO tasks (id, agent_role, request, status) VALUES (?, ?, ?, ?)",
            (task_id, agent_role, request, status),
        )
        conn.commit()

    def complete_task(self, task_id: str, result: str):
        conn = self._get_conn()
        conn.execute(
            "UPDATE tasks SET result=?, status='completed', completed_at=datetime('now') WHERE id=?",
            (result, task_id),
        )
        conn.commit()

    def add_knowledge(self, topic: str, content: str, source_agent: str = None, tags: list = None):
        conn = self._get_conn()
        conn.execute(
            "INSERT INTO knowledge (topic, content, source_agent, tags) VALUES (?, ?, ?, ?)",
            (topic, content, source_agent, json.dumps(tags or [])),
        )
        conn.commit()

    def get_knowledge(self, topic: str = None, limit: int = 10) -> list[dict]:
        conn = self._get_conn()
        if topic:
            rows = conn.execute(
                "SELECT * FROM knowledge WHERE topic LIKE ? ORDER BY created_at DESC LIMIT ?",
                (f"%{topic}%", limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM knowledge ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_recent_tasks(self, agent_role: str = None, limit: int = 10) -> list[dict]:
        conn = self._get_conn()
        if agent_role:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE agent_role=? ORDER BY created_at DESC LIMIT ?",
                (agent_role, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]
