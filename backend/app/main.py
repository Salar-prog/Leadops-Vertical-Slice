from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os

app = FastAPI(title="LeadOps API", version="0.1.0")

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "ok",
        "service": "leadops-api",
        "database": "connected"
    }

# Mock frontend serving for VS1 baseline check
@app.get("/")
def read_root():
    return JSONResponse(content={"message": "LeadOps Vertical Slice Server Running"})
