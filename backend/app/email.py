from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import jinja2
from pathlib import Path
import re

# Email template system
class EmailTemplate(BaseModel):
    id: str
    name: str
    subject_template: str
    body_template: str
    created_at: datetime
    is_active: bool = True

class EmailDraft(BaseModel):
    id: str
    lead_id: str
    template_id: str
    recipient_email: str
    subject: str
    body: str
    status: str = "draft"  # draft, pending_approval, approved, sent, rejected
    created_at: datetime
    updated_at: datetime
    created_by: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    metadata: Dict[str, Any] = {}

# Mock email templates
DEFAULT_EMAIL_TEMPLATES = {
    "lead_qualification": {
        "subject": "Discover {company_name} in {city}, {category}",
        "body": """Hi,

I wanted to share information about {company_name}, a {category} business located in {city}.

Company Details:
- Name: {company_name}
- Category: {category}
- Website: {website}
- Qualification Score: {qualification_score}/100
- Qualification Status: {qualification_status}

Would you like me to provide more information or arrange a meeting?

Best regards,
Your Sales Team"""
    },
    "lead_followup": {
        "subject": "Following up on {company_name}",
        "body": """Hello,

I'm following up regarding {company_name}. I wanted to see if you're interested in learning more about how we can help with your {category} needs.

You can reach me at {email} or call me at {phone}.

Looking forward to your response.

Best regards,
Your Sales Team"""
    }
}

# Email template utilities
def load_email_templates() -> Dict[str, EmailTemplate]:
    """Load email templates from storage."""
    templates = {}
    for template_id, template_data in DEFAULT_EMAIL_TEMPLATES.items():
        templates[template_id] = EmailTemplate(
            id=template_id,
            name=template_data.get("name", template_id),
            subject_template=template_data["subject"],
            body_template=template_data["body"],
            created_at=datetime.utcnow(),
            is_active=True
        )
    return templates

def render_email_template(
    template: EmailTemplate,
    lead_data: Dict[str, Any],
    variables: Optional[Dict[str, Any]] = None
) -> tuple[str, str]:
    """Render email subject and body with lead data."""
    if variables is None:
        variables = {}

    # Merge lead data with variables
    context = {**lead_data, **variables}

    # Handle template variables
    subject = template.subject_template.format(**context)
    body = template.body_template.format(**context)

    return subject, body

def validate_email_address(email: str) -> bool:
    """Validate email address format."""
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_regex, email))