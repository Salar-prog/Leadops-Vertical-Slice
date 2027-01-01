from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Float
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"))
    expires_at = Column(DateTime)

class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String)
    city = Column(String)
    category = Column(String)
    max_results = Column(Integer, default=25)
    status = Column(String, default="draft") # draft, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)

class Business(Base):
    __tablename__ = "businesses"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    osm_id = Column(String, unique=True)
    osm_type = Column(String)
    name = Column(String)
    category = Column(String)
    website = Column(String)
    phone = Column(String)
    email = Column(String)
    address = Column(JSON)
    latitude = Column(Float)
    longitude = Column(Float)
    qualification_score = Column(Integer, default=0)
    qualification_status = Column(String, default="pending") # pending, qualified, unqualified, needs_review
    created_at = Column(DateTime, default=datetime.utcnow)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    type = Column(String) # discovery, enrichment
    payload = Column(JSON)
    status = Column(String, default="queued") # queued, running, succeeded, failed, cancel_requested, cancelled
    attempts = Column(Integer, default=0)
    max_attempts = Column(Integer, default=3)
    worker_id = Column(String)
    heartbeat = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    finished_at = Column(DateTime)
    error = Column(String)

class WorkflowRun(Base):
    __tablename__ = "workflow_runs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    workflow_key = Column(String)
    status = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)

class Lead(Base):
    __tablename__ = "leads"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    osm_id = Column(String, unique=True)
    name = Column(String)
    website = Column(String)
    category = Column(String)
    city = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    qualification_score = Column(Integer, default=0)
    qualification_status = Column(String, default="pending") # pending, qualified, unqualified, needs_review
    created_at = Column(DateTime, default=datetime.utcnow)

class EmailTemplate(Base):
    __tablename__ = "email_templates"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, index=True)
    subject_template = Column(String)
    body_template = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

class EmailDraft(Base):
    __tablename__ = "email_drafts"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    lead_id = Column(String, ForeignKey("leads.id"))
    template_id = Column(String, ForeignKey("email_templates.id"))
    recipient_email = Column(String)
    subject = Column(String)
    body = Column(String)
    status = Column(String, default="draft") # draft, pending_approval, approved, sent, rejected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String, ForeignKey("users.id"))
    approved_by = Column(String, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    rejection_reason = Column(String, nullable=True)
    extra_data = Column(JSON, default={})  # Store additional data

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email_draft_id = Column(String, ForeignKey("email_drafts.id"))
    requested_by = Column(String, ForeignKey("users.id"))
    requested_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="pending") # pending, approved, rejected, cancelled
    approvers = Column(JSON)  # List of user IDs
    rejection_reason = Column(String, nullable=True)
    comments = Column(String, nullable=True)
    approved_by = Column(String, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

class ApprovalAction(Base):
    __tablename__ = "approval_actions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    approval_request_id = Column(String, ForeignKey("approval_requests.id"))
    action = Column(String) # approve, reject, cancel
    performed_by = Column(String, ForeignKey("users.id"))
    performed_at = Column(DateTime, default=datetime.utcnow)
    reason = Column(String)
    extra_data = Column(JSON, default={})  # Store additional data
