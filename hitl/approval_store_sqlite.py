"""
Layer 5: Persistent approval store (SQLite).
Falls back to in-memory if DB path not configured.
"""

import os
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional

DB_PATH = os.getenv("HITL_DB_PATH", "")
USE_PERSISTENT = bool(DB_PATH)


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class PendingAction:
    action_id: str
    action: str
    risk_category: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: datetime = None
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


def _get_conn():
    if not USE_PERSISTENT:
        return None
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS hitl_approvals (
            action_id TEXT PRIMARY KEY,
            action TEXT NOT NULL,
            risk_category TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            decided_at TEXT,
            decided_by TEXT
        )
    """)
    conn.commit()


# In-memory fallback
_store = {}


def create_pending(action: str, risk_category: str) -> str:
    action_id = str(uuid.uuid4())[:8]
    if USE_PERSISTENT:
        conn = _get_conn()
        if conn:
            try:
                _init_db(conn)
                conn.execute(
                    "INSERT INTO hitl_approvals (action_id, action, risk_category, status, created_at) VALUES (?, ?, ?, ?, ?)",
                    (action_id, action, risk_category, ApprovalStatus.PENDING.value, datetime.utcnow().isoformat()),
                )
                conn.commit()
            finally:
                conn.close()
    else:
        _store[action_id] = PendingAction(
            action_id=action_id, action=action, risk_category=risk_category
        )
    return action_id


def _row_to_pending(row) -> PendingAction:
    return PendingAction(
        action_id=row["action_id"],
        action=row["action"],
        risk_category=row["risk_category"],
        status=ApprovalStatus(row["status"]),
        created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
        decided_at=datetime.fromisoformat(row["decided_at"]) if row["decided_at"] else None,
        decided_by=row["decided_by"],
    )


def get_pending(action_id: str) -> Optional[PendingAction]:
    if USE_PERSISTENT:
        conn = _get_conn()
        if conn:
            try:
                cur = conn.execute(
                    "SELECT * FROM hitl_approvals WHERE action_id = ?", (action_id,)
                )
                row = cur.fetchone()
                if row:
                    return _row_to_pending(dict(row))
            finally:
                conn.close()
        return None
    return _store.get(action_id)


def approve(action_id: str, decided_by: str = "api") -> bool:
    if USE_PERSISTENT:
        conn = _get_conn()
        if conn:
            try:
                cur = conn.execute(
                    "UPDATE hitl_approvals SET status = ?, decided_at = ?, decided_by = ? WHERE action_id = ? AND status = 'pending'",
                    (ApprovalStatus.APPROVED.value, datetime.utcnow().isoformat(), decided_by, action_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()
        return False
    p = _store.get(action_id)
    if not p or p.status != ApprovalStatus.PENDING:
        return False
    p.status = ApprovalStatus.APPROVED
    p.decided_at = datetime.utcnow()
    p.decided_by = decided_by
    return True


def reject(action_id: str, decided_by: str = "api") -> bool:
    if USE_PERSISTENT:
        conn = _get_conn()
        if conn:
            try:
                cur = conn.execute(
                    "UPDATE hitl_approvals SET status = ?, decided_at = ?, decided_by = ? WHERE action_id = ? AND status = 'pending'",
                    (ApprovalStatus.REJECTED.value, datetime.utcnow().isoformat(), decided_by, action_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()
        return False
    p = _store.get(action_id)
    if not p or p.status != ApprovalStatus.PENDING:
        return False
    p.status = ApprovalStatus.REJECTED
    p.decided_at = datetime.utcnow()
    p.decided_by = decided_by
    return True


def list_pending() -> list:
    if USE_PERSISTENT:
        conn = _get_conn()
        if conn:
            try:
                cur = conn.execute(
                    "SELECT * FROM hitl_approvals WHERE status = 'pending' ORDER BY created_at"
                )
                return [_row_to_pending(dict(r)) for r in cur.fetchall()]
            finally:
                conn.close()
        return []
    return [p for p in _store.values() if p.status == ApprovalStatus.PENDING]
