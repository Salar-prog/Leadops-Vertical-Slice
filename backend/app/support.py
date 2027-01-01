from fastapi import APIRouter, Request, HTTPException, status
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import datetime

support_router = APIRouter()
templates = Jinja2Templates(directory="backend/templates")

class SupportTicket(BaseModel):
    lead_id: str
    subject: str
    description: str
    urgency: str  # low, medium, high

@support_router.get("/support")
def read_support_page(request: Request):
    return templates.TemplateResponse("support.html", {"request": request})

@support_router.post("/support/tickets")
def create_support_ticket(ticket: SupportTicket):
    # In a real implementation, save to database
    print(f"New support ticket: {ticket.dict()}")
    return {"message": "Support ticket submitted", "ticket": ticket.dict()}
