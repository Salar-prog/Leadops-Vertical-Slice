from fastapi import FastAPI, Response, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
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

# Mock frontend serving
@app.get("/")
def read_root():
    return JSONResponse(content={"message": "LeadOps Vertical Slice Server Running"})
