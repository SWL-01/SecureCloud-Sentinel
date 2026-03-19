"""
HITL Detector: Identifies high-risk AI agent actions that require human approval.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional

# High-risk action categories
class RiskCategory(str, Enum):
    FILE_DELETION = "file_deletion"
    DATA_TRANSFER = "data_transfer"
    PERMISSION_CHANGE = "permission_change"
    UNKNOWN = "unknown"


# Patterns for each risk category (case-insensitive substring match)
RISK_PATTERNS = {
    RiskCategory.FILE_DELETION: [
        "rm ", "rm -", "del ", "delete file", "remove file", "unlink", "shred",
        "delete folder", "rmdir", "erase file",
    ],
    RiskCategory.DATA_TRANSFER: [
        "send to", "export", "transfer data", "exfiltrate", "upload to external",
        "curl http", "wget http", "scp ", "rsync ", "copy to remote",
        "email to", "post to external", "data export",
    ],
    RiskCategory.PERMISSION_CHANGE: [
        "chmod ", "chown ", "sudo ", "elevate", "grant permission",
        "change owner", "set permissions", "make executable",
    ],
}


@dataclass
class RiskResult:
    is_high_risk: bool
    category: Optional[RiskCategory] = None
    matched_pattern: Optional[str] = None


def is_high_risk_action(action: str) -> RiskResult:
    """
    Check if an intended action is high-risk and requires human approval.
    Returns RiskResult with category if high-risk.
    """
    action_lower = action.strip().lower()
    if not action_lower:
        return RiskResult(is_high_risk=False)

    for category, patterns in RISK_PATTERNS.items():
        for pattern in patterns:
            if pattern in action_lower:
                return RiskResult(
                    is_high_risk=True,
                    category=category,
                    matched_pattern=pattern,
                )

    return RiskResult(is_high_risk=False)
