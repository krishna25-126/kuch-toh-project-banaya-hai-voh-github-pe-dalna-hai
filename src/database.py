import os
import sqlite3
import json
from datetime import datetime
from contextlib import contextmanager

DB_PATH = os.getenv("OPENCLAW_DB_PATH", "openclaw_agent.db")


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create all tables if they don't exist."""
    with get_connection() as conn:
        c = conn.cursor()

        c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plane_task_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            complexity_tier TEXT,
            selected_model TEXT,
            status TEXT,
            output_file TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS subtask_proposals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_task_id TEXT NOT NULL,
            proposed_items TEXT,
            approved INTEGER DEFAULT 0,
            version INTEGER DEFAULT 1,
            created_at TEXT
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS permission_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            action_description TEXT,
            status TEXT DEFAULT 'pending',
            requested_at TEXT,
            resolved_at TEXT
        )
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS agent_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT,
            event_type TEXT,
            payload TEXT,
            timestamp TEXT
        )
        """)

        print("[DB] Tables ready")


def upsert_task(plane_task_id: str, title: str, complexity_tier: str = None,
                 selected_model: str = None, status: str = None, output_file: str = None):
    """Insert a new task or update an existing one."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        c = conn.cursor()
        existing = c.execute(
            "SELECT id FROM tasks WHERE plane_task_id = ?", (plane_task_id,)
        ).fetchone()

        if existing:
            c.execute("""
                UPDATE tasks
                SET title = ?, complexity_tier = COALESCE(?, complexity_tier),
                    selected_model = COALESCE(?, selected_model),
                    status = COALESCE(?, status),
                    output_file = COALESCE(?, output_file),
                    updated_at = ?
                WHERE plane_task_id = ?
            """, (title, complexity_tier, selected_model, status, output_file, now, plane_task_id))
        else:
            c.execute("""
                INSERT INTO tasks (plane_task_id, title, complexity_tier, selected_model, status, output_file, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (plane_task_id, title, complexity_tier, selected_model, status, output_file, now, now))


def save_subtask_proposal(parent_task_id: str, items: list, approved: bool = False):
    """Save a subtask proposal — records what was proposed and whether approved."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO subtask_proposals (parent_task_id, proposed_items, approved, created_at)
            VALUES (?, ?, ?, ?)
        """, (parent_task_id, json.dumps(items), int(approved), now))


def save_permission_request(task_id: str, action_description: str, status: str = "pending"):
    """Log a permission request for sensitive actions."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO permission_requests (task_id, action_description, status, requested_at)
            VALUES (?, ?, ?, ?)
        """, (task_id, action_description, status, now))


def resolve_permission_request(request_id: int, status: str):
    """Mark a permission request as granted or denied."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            UPDATE permission_requests
            SET status = ?, resolved_at = ?
            WHERE id = ?
        """, (status, now, request_id))


def log_event(task_id: str, event_type: str, payload: dict):
    """Log any agent action — comment, status_change, model_call, subtask_created, etc."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO agent_log (task_id, event_type, payload, timestamp)
            VALUES (?, ?, ?, ?)
        """, (task_id, event_type, json.dumps(payload), now))


def get_all_tasks() -> list:
    """Fetch all tasks from the database, most recent first."""
    with get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def get_task(plane_task_id: str) -> dict:
    """Fetch a single task by Plane task ID."""
    with get_connection() as conn:
        c = conn.cursor()
        row = c.execute(
            "SELECT * FROM tasks WHERE plane_task_id = ?", (plane_task_id,)
        ).fetchone()
        return dict(row) if row else None


def get_task_logs(task_id: str) -> list:
    """Fetch full audit log for one task in chronological order."""
    with get_connection() as conn:
        c = conn.cursor()
        rows = c.execute(
            "SELECT * FROM agent_log WHERE task_id = ? ORDER BY timestamp ASC", (task_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def get_subtask_proposals(parent_task_id: str) -> list:
    """Fetch all subtask proposals for a task."""
    with get_connection() as conn:
        c = conn.cursor()
        rows = c.execute(
            "SELECT * FROM subtask_proposals WHERE parent_task_id = ? ORDER BY created_at ASC",
            (parent_task_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def is_task_processed(plane_task_id: str) -> bool:
    """Check if a task is already tracked in the database — survives agent restarts."""
    with get_connection() as conn:
        c = conn.cursor()
        row = c.execute(
            "SELECT id FROM tasks WHERE plane_task_id = ?", (plane_task_id,)
        ).fetchone()
        return row is not None


def get_stats() -> dict:
    """Research statistics — complexity distribution, model usage, status breakdown."""
    with get_connection() as conn:
        c = conn.cursor()

        total = c.execute("SELECT COUNT(*) as n FROM tasks").fetchone()["n"]

        by_complexity = c.execute("""
            SELECT complexity_tier, COUNT(*) as count
            FROM tasks
            WHERE complexity_tier IS NOT NULL
            GROUP BY complexity_tier
        """).fetchall()

        by_model = c.execute("""
            SELECT selected_model, COUNT(*) as count
            FROM tasks
            WHERE selected_model IS NOT NULL
            GROUP BY selected_model
        """).fetchall()

        by_status = c.execute("""
            SELECT status, COUNT(*) as count
            FROM tasks
            WHERE status IS NOT NULL
            GROUP BY status
        """).fetchall()

        total_logs = c.execute("SELECT COUNT(*) as n FROM agent_log").fetchone()["n"]

        return {
            "total_tasks": total,
            "total_log_events": total_logs,
            "by_complexity": {r["complexity_tier"]: r["count"] for r in by_complexity},
            "by_model": {r["selected_model"]: r["count"] for r in by_model},
            "by_status": {r["status"]: r["count"] for r in by_status},
        }


if __name__ == "__main__":
    init_db()
    print("Database initialized at:", DB_PATH)