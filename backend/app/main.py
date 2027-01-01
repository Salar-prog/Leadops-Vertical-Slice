from fastapi import FastAPI, Response, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
import uuid
from datetime import datetime
from typing import List, Optional
from . import models, schemas, auth, database, email, approval, smtp

app = FastAPI(title="LeadOps API", version="0.1.0")

# Ensure data directory exists for SQLite
os.makedirs("data", exist_ok=True)
models.Base.metadata.create_all(bind=database.engine)

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "ok",
        "service": "leadops-api",
        "database": "connected"
    }

@app.post("/api/v1/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Using user.id as a simple token for the vertical slice
    return {"access_token": user.id, "token_type": "bearer"}

@app.get("/api/v1/auth/me", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# Automations (n8n integration)
@app.get("/api/v1/automations")
def get_automations(current_user: models.User = Depends(auth.get_current_user)):
    return [
        {
            "key": "vs-01-discover-enrich-qualify",
            "name": "VS-01 Business Discovery, Enrichment and Qualification",
            "status": "active",
            "last_run": None
        }
    ]

@app.post("/api/v1/automations/{key}/run")
def run_automation(key: str, current_user: models.User = Depends(auth.get_current_user)):
    # Here we would call the n8n production webhook
    return {"message": f"Automation {key} triggered"}

# Internal API for n8n to call
@app.get("/api/internal/v1/settings/workflow-flags")
def get_workflow_flags():
    # schedule_enabled flag
    return {"schedule_enabled": True}

@app.post("/api/internal/v1/discovery/enqueue")
def enqueue_discovery(payload: dict):
    return {"message": "Discovery enqueued", "job_id": "mock-id"}

# CRM endpoints
@app.get("/api/v1/crm/leads", response_model=List[schemas.LeadListItem])
def list_leads(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    leads = db.query(models.Lead).all()
    return [
        schemas.LeadListItem(
            id=str(lead.id),
            name=lead.name,
            website=lead.website,
            qualification_status=lead.qualification_status,
            qualification_score=lead.qualification_score,
        )
        for lead in leads
    ]

# Email and Approval endpoints
@app.get("/api/v1/crm/leads/{lead_id}/drafts", response_model=List[schemas.EmailDraft])
def list_email_drafts(
    lead_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    email_drafts = db.query(models.EmailDraft).filter(models.EmailDraft.lead_id == lead_id).all()
    return email_drafts

@app.post("/api/v1/crm/leads/{lead_id}/drafts", response_model=schemas.EmailDraft)
def create_email_draft(
    lead_id: str,
    draft: schemas.EmailDraftCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    # Verify lead exists
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    
    # Get template
    template = db.query(models.EmailTemplate).filter(models.EmailTemplate.id == draft.template_id).first()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email template not found",
        )
    
    # Render email
    from backend.app.email import render_email_template
    subject, body = render_email_template(
        template=template,
        lead_data={
            "company_name": lead.name,
            "city": lead.city,
            "category": lead.category,
            "website": lead.website,
            "qualification_score": lead.qualification_score,
            "qualification_status": lead.qualification_status,
        },
        variables=draft.metadata
    )
    
    # Create email draft
    email_draft = models.EmailDraft(
        id=str(uuid.uuid4()),
        lead_id=lead_id,
        template_id=draft.template_id,
        recipient_email=draft.recipient_email,
        subject=subject,
        body=body,
        created_by=current_user.id,
    )
    db.add(email_draft)
    db.commit()
    db.refresh(email_draft)
    
    # Create approval request
    approval_request = models.ApprovalRequest(
        id=str(uuid.uuid4()),
        email_draft_id=email_draft.id,
        requested_by=current_user.id,
        approvers=[current_user.id],  # Creator can approve their own drafts for now
    )
    db.add(approval_request)
    db.commit()
    db.refresh(approval_request)
    
    return email_draft

@app.get("/api/v1/crm/leads/{lead_id}/drafts/{draft_id}", response_model=schemas.EmailDraft)
def get_email_draft(
    lead_id: str,
    draft_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    email_draft = db.query(models.EmailDraft).filter(
        models.EmailDraft.id == draft_id,
        models.EmailDraft.lead_id == lead_id
    ).first()
    if not email_draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email draft not found",
        )
    return email_draft

@app.post("/api/v1/crm/leads/{lead_id}/drafts/{draft_id}/approve", response_model=schemas.EmailDraft)
def approve_email_draft(
    lead_id: str,
    draft_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    email_draft = db.query(models.EmailDraft).filter(
        models.EmailDraft.id == draft_id,
        models.EmailDraft.lead_id == lead_id
    ).first()
    if not email_draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email draft not found",
        )
    
    if email_draft.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only drafts can be approved",
        )
    
    email_draft.status = "approved"
    email_draft.approved_by = current_user.id
    email_draft.approved_at = datetime.utcnow()
    
    # Update approval request
    approval_request = db.query(models.ApprovalRequest).filter(
        models.ApprovalRequest.email_draft_id == draft_id,
        models.ApprovalRequest.status == "pending"
    ).first()
    if approval_request:
        approval_request.status = "approved"
        approval_request.approved_by = current_user.id
        approval_request.approved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(email_draft)
    return email_draft

@app.post("/api/v1/crm/leads/{lead_id}/drafts/{draft_id}/reject", response_model=schemas.EmailDraft)
def reject_email_draft(
    lead_id: str,
    draft_id: str,
    rejection_reason: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    email_draft = db.query(models.EmailDraft).filter(
        models.EmailDraft.id == draft_id,
        models.EmailDraft.lead_id == lead_id
    ).first()
    if not email_draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email draft not found",
        )
    
    if email_draft.status not in ["draft", "pending_approval"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only drafts and pending approval can be rejected",
        )
    
    email_draft.status = "rejected"
    email_draft.rejection_reason = rejection_reason
    
    # Update approval request
    approval_request = db.query(models.ApprovalRequest).filter(
        models.ApprovalRequest.email_draft_id == draft_id,
        models.ApprovalRequest.status == "pending"
    ).first()
    if approval_request:
        approval_request.status = "rejected"
        approval_request.rejection_reason = rejection_reason
    
    db.commit()
    db.refresh(email_draft)
    return email_draft

@app.post("/api/v1/crm/leads/{lead_id}/drafts/{draft_id}/send", response_model=schemas.EmailDraft)
def send_email_draft(
    lead_id: str,
    draft_id: str,
    smtp_config: schemas.SMTPConfig,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    email_draft = db.query(models.EmailDraft).filter(
        models.EmailDraft.id == draft_id,
        models.EmailDraft.lead_id == lead_id
    ).first()
    if not email_draft:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email draft not found",
        )
    
    if email_draft.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only approved drafts can be sent",
        )
    
    # Send email
    email_service = email.EmailService(smtp_config)
    response = email_service.send_email(
        to_email=email_draft.recipient_email,
        subject=email_draft.subject,
        body=email_draft.body,
    )
    
    if response.success:
        email_draft.status = "sent"
        email_draft.metadata["message_id"] = response.message_id
    else:
        email_draft.status = "failed"
        if "error_message" not in email_draft.metadata:
            email_draft.metadata["error_message"] = response.error_message
    
    db.commit()
    db.refresh(email_draft)
    return email_draft

@app.get("/api/v1/crm/approval-requests", response_model=List[schemas.ApprovalRequest])
def list_approval_requests(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    approval_requests = db.query(models.ApprovalRequest).all()
    return approval_requests

@app.post("/api/v1/crm/approval-requests/{request_id}/approve", response_model=schemas.ApprovalRequest)
def approve_approval_request(
    request_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    approval_request = db.query(models.ApprovalRequest).filter(models.ApprovalRequest.id == request_id).first()
    if not approval_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )
    
    if approval_request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requests can be approved",
        )
    
    # Check if user is an approver
    if current_user.id not in approval_request.approvers:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to approve this request",
        )
    
    approval_request.status = "approved"
    approval_request.approved_by = current_user.id
    approval_request.approved_at = datetime.utcnow()
    
    # Update email draft status
    email_draft = db.query(models.EmailDraft).filter(models.EmailDraft.id == approval_request.email_draft_id).first()
    if email_draft:
        email_draft.status = "approved"
        email_draft.approved_by = current_user.id
        email_draft.approved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(approval_request)
    return approval_request

@app.post("/api/v1/crm/approval-requests/{request_id}/reject", response_model=schemas.ApprovalRequest)
def reject_approval_request(
    request_id: str,
    rejection_reason: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    approval_request = db.query(models.ApprovalRequest).filter(models.ApprovalRequest.id == request_id).first()
    if not approval_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval request not found",
        )
    
    if approval_request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requests can be rejected",
        )
    
    # Check if user is an approver
    if current_user.id not in approval_request.approvers:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to reject this request",
        )
    
    approval_request.status = "rejected"
    approval_request.rejection_reason = rejection_reason
    
    # Update email draft status
    email_draft = db.query(models.EmailDraft).filter(models.EmailDraft.id == approval_request.email_draft_id).first()
    if email_draft:
        email_draft.status = "rejected"
        email_draft.rejection_reason = rejection_reason
    
    db.commit()
    db.refresh(approval_request)
    return approval_request

@app.post("/api/v1/crm/leads", response_model=schemas.Lead)
def create_lead(
    lead: schemas.LeadCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    # Check for duplicate osm_id
    existing = db.query(models.Lead).filter(models.Lead.osm_id == lead.osm_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead with this OSM ID already exists",
        )
    db_lead = models.Lead(
        id=str(uuid.uuid4()),
        osm_id=lead.osm_id,
        name=lead.name,
        website=lead.website,
        category=lead.category,
        city=lead.city,
        latitude=lead.latitude,
        longitude=lead.longitude,
        qualification_score=lead.qualification_score,
        qualification_status=lead.qualification_status,
    )
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    return db_lead

@app.get("/api/v1/crm/leads/{lead_id}", response_model=schemas.Lead)
def get_lead(
    lead_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    return lead

@app.post("/api/v1/crm/leads/{lead_id}/qualify", response_model=schemas.Lead)
async def qualify_lead(
    lead_id: str,
    keywords: List[str],
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db),
):
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    from worker.app.enrichment import qualify_business
    # Prepare business data from lead
    business_data = {"name": lead.name, "website": lead.website}
    is_qualified = await qualify_business(business_data, keywords)
    if is_qualified:
        lead.qualification_status = "qualified"
        lead.qualification_score = 100
    else:
        lead.qualification_status = "unqualified"
    db.commit()
    db.refresh(lead)
    return lead

# Support System
from . import support
app.include_router(support.support_router)

# Mock frontend serving
@app.get("/")
def read_root():
    return JSONResponse(content={"message": "LeadOps Vertical Slice Server Running"})
