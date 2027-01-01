from pydantic import BaseModel
from typing import Optional, List, Literal
from datetime import datetime, timedelta
from enum import Enum
import uuid

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class ApprovalRequest(BaseModel):
    id: str
    email_draft_id: str
    requested_by: str
    requested_at: datetime
    status: ApprovalStatus = ApprovalStatus.PENDING
    approvers: List[str]
    rejection_reason: Optional[str] = None
    comments: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

class ApprovalAction(BaseModel):
    id: str
    approval_request_id: str
    action: Literal["approve", "reject", "cancel"]
    performed_by: str
    performed_at: datetime
    reason: str
    metadata: dict = {}

# Approval workflow utilities
def create_approval_request(
    email_draft_id: str,
    requested_by: str,
    approvers: List[str],
    expires_hours: int = 24
) -> ApprovalRequest:
    """Create an approval request for an email draft."""
    return ApprovalRequest(
        id=str(uuid.uuid4()),
        email_draft_id=email_draft_id,
        requested_by=requested_by,
        requested_at=datetime.utcnow(),
        status=ApprovalStatus.PENDING,
        approvers=approvers,
        expires_at=datetime.utcnow() + datetime.timedelta(hours=expires_hours)
    )

def process_approval_action(
    approval_request: ApprovalRequest,
    action: str,
    performed_by: str,
    reason: str,
    metadata: dict = {}
) -> tuple[ApprovalRequest, ApprovalAction]:
    """Process an approval action (approve, reject, or cancel)."""
    action_record = ApprovalAction(
        id=str(uuid.uuid4()),
        approval_request_id=approval_request.id,
        action=action,
        performed_by=performed_by,
        performed_at=datetime.utcnow(),
        reason=reason,
        metadata=metadata
    )

    if action == "approve":
        approval_request.status = ApprovalStatus.APPROVED
        approval_request.approved_by = performed_by
        approval_request.approved_at = datetime.utcnow()
    elif action == "reject":
        approval_request.status = ApprovalStatus.REJECTED
        approval_request.rejection_reason = reason
    elif action == "cancel":
        approval_request.status = ApprovalStatus.CANCELLED

    return approval_request, action_record

def can_approve_request(approval_request: ApprovalRequest, user_id: str) -> bool:
    """Check if a user can approve a request."""
    if approval_request.status != ApprovalStatus.PENDING:
        return False

    if approval_request.expires_at and datetime.utcnow() > approval_request.expires_at:
        return False

    return user_id in approval_request.approvers