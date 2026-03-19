"""
Slack client for HITL notifications.
Uses Incoming Webhook (simplest) or Bot Token (chat.postMessage).
"""

import os
import json
import httpx
from typing import Optional
from datetime import datetime


def send_hitl_alert(
    action: str,
    action_id: str,
    risk_category: str,
    base_url: Optional[str] = None,
) -> bool:
    """
    Send Slack notification for pending HITL approval.
    Returns True if sent successfully.
    """
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        print("[HITL] SLACK_WEBHOOK_URL not set - skipping Slack notification")
        return False

    base = base_url or os.getenv("HITL_BASE_URL", "http://localhost:8001")
    approve_cmd = f"POST {base}/api/approve/{action_id}"
    reject_cmd = f"POST {base}/api/reject/{action_id}"

    payload = {
        "text": f"🚨 *HITL Approval Required* – SecureCloud Sentinel",
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "🚨 Human Approval Required", "emoji": True},
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Action ID:*\n`{action_id}`"},
                    {"type": "mrkdwn", "text": f"*Risk Category:*\n{risk_category}"},
                    {"type": "mrkdwn", "text": f"*Requested Action:*\n```{action[:500]}```"},
                    {"type": "mrkdwn", "text": f"*Time:*\n{datetime.utcnow().isoformat()}Z"},
                ],
            },
            {"type": "divider"},
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*How to respond:*\n• Approve: `{approve_cmd}`\n• Reject: `{reject_cmd}`",
                },
            },
        ],
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(webhook_url, json=payload)
            resp.raise_for_status()
            return True
    except Exception as e:
        print(f"[HITL] Failed to send Slack notification: {e}")
        return False
