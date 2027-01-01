from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Any

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class CampaignBase(BaseModel):
    name: str
    city: str
    category: str
    max_results: int = 25

class CampaignCreate(CampaignBase):
    pass

class Campaign(CampaignBase):
    id: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class LeadBase(BaseModel):
    name: str
    website: str
    category: str
    city: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    qualification_score: int = 0
    qualification_status: str = "pending"

class LeadCreate(LeadBase):
    osm_id: str

class Lead(LeadBase):
    id: str
    osm_id: str
    created_at: datetime

    class Config:
        from_attributes = True

class LeadListItem(BaseModel):
    id: str
    name: str
    website: str
    qualification_status: str
    qualification_score: int

# Email and Approval Schemas
class EmailTemplate(BaseModel):
    id: str
    name: str
    subject_template: str
    body_template: str
    created_at: datetime
    is_active: bool = True

class EmailDraftCreate(BaseModel):
    lead_id: str
    template_id: str
    recipient_email: str
    metadata: dict = {}

class EmailDraft(EmailDraftCreate):
    id: str
    subject: str
    body: str
    status: str
    created_at: datetime
    updated_at: datetime
    created_by: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None

class ApprovalRequest(BaseModel):
    id: str
    email_draft_id: str
    requested_by: str
    requested_at: datetime
    status: str
    approvers: List[str]
    rejection_reason: Optional[str] = None
    comments: Optional[str] = None
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

class ApprovalAction(BaseModel):
    id: str
    approval_request_id: str
    action: str
    performed_by: str
    performed_at: datetime
    reason: str
    metadata: dict = {}

# SMTP Configuration
class SMTPConfig(BaseModel):
    host: str
    port: int = 587
    username: str
    password: str
    use_tls: bool = True
    from_email: str
    timeout: int = 30
