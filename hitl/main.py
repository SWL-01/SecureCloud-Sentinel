"""
Human-in-the-Loop (HITL) Approval Service
Layers: Rate Limit (1), Structured Logging (4), Persistent Store (5)
"""

import os
from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from auth.api_key import verify_api_key, verify_admin_api_key
from middleware.logging import get_logger, log_request
from .detector import is_high_risk_action
from .slack_client import send_hitl_alert
from .approval_store_sqlite import (
    create_pending,
    get_pending,
    approve,
    reject,
    list_pending,
    ApprovalStatus,
)

app = FastAPI(title="SecureCloud Sentinel HITL", description="Human-in-the-Loop approval for high-risk AI actions")

# Layer 1: Rate Limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

logger = get_logger("hitl")


@app.get("/health")
async def health():
    """Health check (no auth required, for load balancers)."""
    return {"status": "ok", "service": "hitl"}


class ActionRequest(BaseModel):
    action: str = Field(..., max_length=65536)  # Layer 2: 64KB max
    context: Optional[str] = Field(None, max_length=4096)


class ApprovalResponse(BaseModel):
    status: str  # "approved" | "pending" | "rejected"
    action_id: Optional[str] = None
    message: str


@app.post("/api/check", response_model=ApprovalResponse)
@limiter.limit("120/minute")
async def check_action(req: Request, request: ActionRequest, _: str = Depends(verify_api_key)):
    """
    Check if an action requires human approval.
    - Low-risk: returns immediately with status=approved
    - High-risk: queues for approval, sends Slack, returns status=pending
    """
    log_request(logger, req, "check")
    result = is_high_risk_action(request.action)

    if not result.is_high_risk:
        return ApprovalResponse(
            status="approved",
            message="Action is low-risk. No approval required.",
        )

    # High-risk: create pending approval and send Slack
    action_id = create_pending(request.action, result.category.value)
    base_url = os.getenv("HITL_BASE_URL", "http://localhost:8001")
    send_hitl_alert(
        action=request.action,
        action_id=action_id,
        risk_category=result.category.value,
        base_url=base_url,
    )

    return ApprovalResponse(
        status="pending",
        action_id=action_id,
        message="High-risk action detected. Slack notification sent. Awaiting human approval.",
    )


@app.get("/api/approval/{action_id}")
async def get_approval_status(action_id: str, _: str = Depends(verify_api_key)):
    """Poll approval status for an action."""
    p = get_pending(action_id)
    if not p:
        raise HTTPException(status_code=404, detail="Action not found")
    return {
        "action_id": p.action_id,
        "action": p.action,
        "risk_category": p.risk_category,
        "status": p.status.value,
        "created_at": p.created_at.isoformat(),
        "decided_at": p.decided_at.isoformat() if p.decided_at else None,
    }


@app.post("/api/approve/{action_id}")
async def approve_action(action_id: str, _: str = Depends(verify_admin_api_key)):
    """Admin approves a pending high-risk action."""
    if approve(action_id):
        return {"status": "approved", "action_id": action_id, "message": "Action approved."}
    raise HTTPException(status_code=404, detail="Action not found or already decided")


@app.post("/api/reject/{action_id}")
async def reject_action(action_id: str, _: str = Depends(verify_admin_api_key)):
    """Admin rejects a pending high-risk action."""
    if reject(action_id):
        return {"status": "rejected", "action_id": action_id, "message": "Action rejected."}
    raise HTTPException(status_code=404, detail="Action not found or already decided")


@app.get("/api/pending")
async def list_pending_actions(_: str = Depends(verify_admin_api_key)):
    """List all pending actions (for admin dashboard)."""
    return [
        {
            "action_id": p.action_id,
            "action": p.action,
            "risk_category": p.risk_category,
            "created_at": p.created_at.isoformat(),
        }
        for p in list_pending()
    ]
