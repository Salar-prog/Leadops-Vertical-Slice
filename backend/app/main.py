from fastapi import FastAPI, Response, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
import uuid
from typing import List
from . import models, schemas, auth, database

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
def list_leads(current_user: models.User = Depends(auth.get_current_user)):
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

# Mock frontend serving
@app.get("/")
def read_root():
    return JSONResponse(content={"message": "LeadOps Vertical Slice Server Running"})
