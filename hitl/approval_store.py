"""
In-memory store for pending HITL approvals.
For production, replace with Redis/DynamoDB.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, Optional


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
    created_at: datetime = field(default_factory=datetime.utcnow)
    decided_at: Optional[datetime] = None
    decided_by: Optional[str] = None


_store: Dict[str, PendingAction] = {}


def create_pending(action: str, risk_category: str) -> str:
    """Create a pending action and return its ID."""
    action_id = str(uuid.uuid4())[:8]
    _store[action_id] = PendingAction(
        action_id=action_id,
        action=action,
        risk_category=risk_category,
    )
    return action_id


def get_pending(action_id: str) -> Optional[PendingAction]:
    """Get a pending action by ID."""
    return _store.get(action_id)


def approve(action_id: str, decided_by: str = "api") -> bool:
    """Mark action as approved. Returns True if found and was pending."""
    p = _store.get(action_id)
    if not p or p.status != ApprovalStatus.PENDING:
        return False
    p.status = ApprovalStatus.APPROVED
    p.decided_at = datetime.utcnow()
    p.decided_by = decided_by
    return True


def reject(action_id: str, decided_by: str = "api") -> bool:
    """Mark action as rejected. Returns True if found and was pending."""
    p = _store.get(action_id)
    if not p or p.status != ApprovalStatus.PENDING:
        return False
    p.status = ApprovalStatus.REJECTED
    p.decided_at = datetime.utcnow()
    p.decided_by = decided_by
    return True


def list_pending() -> list[PendingAction]:
    """List all pending actions."""
    return [p for p in _store.values() if p.status == ApprovalStatus.PENDING]
