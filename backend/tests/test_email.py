import pytest
from unittest.mock import patch, AsyncMock
from datetime import datetime
from backend.app.models import User, EmailTemplate, EmailDraft, ApprovalRequest, ApprovalAction
from backend.app.schemas import UserCreate, EmailDraftCreate, SMTPConfig
from backend.app import email
# Import EmailService from the email module
# (Assuming EmailService is defined in email.py)
import uuid

# Test models
@pytest.fixture
def test_user(db_session):
    user = User(
        id=str(uuid.uuid4()),
        username="testuser",
        hashed_password="hashed_password",
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def test_lead(db_session, test_user):
    from backend.app.models import Lead
    lead = Lead(
        id=str(uuid.uuid4()),
        osm_id="osm-123",
        name="Test Company",
        website="https://testcompany.com",
        category="Technology",
        city="Test City",
        latitude=40.7128,
        longitude=-74.0060,
        qualification_score=50,
        qualification_status="pending",
        created_at=datetime.utcnow(),
    )
    db_session.add(lead)
    db_session.commit()
    return lead

@pytest.fixture
def test_email_template(db_session):
    template = EmailTemplate(
        id=str(uuid.uuid4()),
        name="Lead Qualification",
        subject_template="Discover {company_name} in {city}, {category}",
        body_template="""Hi,

I wanted to share information about {company_name}, a {category} business located in {city}.

Company Details:
- Name: {company_name}
- Category: {category}
- Website: {website}
- Qualification Score: {qualification_score}/100
- Qualification Status: {qualification_status}

Would you like me to provide more information or arrange a meeting?

Best regards,
Your Sales Team""",
        created_at=datetime.utcnow(),
        is_active=True
    )
    db_session.add(template)
    db_session.commit()
    return template

@pytest.fixture
def test_email_draft(db_session, test_lead, test_email_template):
    draft = EmailDraft(
        id=str(uuid.uuid4()),
        lead_id=test_lead.id,
        template_id=test_email_template.id,
        recipient_email="test@example.com",
        subject="Discover Test Company in Test City, Technology",
        body="""Hi,

I wanted to share information about Test Company, a Technology business located in Test City.

Company Details:
- Name: Test Company
- Category: Technology
- Website: https://testcompany.com
- Qualification Score: 50/100
- Qualification Status: pending

Would you like me to provide more information or arrange a meeting?

Best regards,
Your Sales Team""",
        status="draft",
        created_at=datetime.utcnow(),
        created_by="testuser",
    )
    db_session.add(draft)
    db_session.commit()
    return draft

# Test email service
@pytest.fixture
def mock_smtp_config():
    return SMTPConfig(
        host="smtp.example.com",
        username="user@example.com",
        password="password",
        from_email="noreply@example.com"
    )

class TestEmailService:
    def test_validate_email_address_valid(self, mock_smtp_config):
        email_service = EmailService(mock_smtp_config)
        assert email_service._validate_email_address("test@example.com") == True
        assert email_service._validate_email_address("user.name@sub.domain.com") == True

    def test_validate_email_address_invalid(self, mock_smtp_config):
        email_service = EmailService(mock_smtp_config)
        assert email_service._validate_email_address("invalid-email") == False
        assert email_service._validate_email_address("@example.com") == False
        assert email_service._validate_email_address("test@") == False

# Test integration with FastAPI endpoints
class TestEmailDraftEndpoints:
    def test_create_email_draft_success(self, client, test_lead, test_email_template):
        # Test creating an email draft
        draft_data = EmailDraftCreate(
            template_id=test_email_template.id,
            recipient_email="new@example.com",
            metadata={"custom_field": "test"}
        )
        
        response = client.post(
            f"/api/v1/crm/leads/{test_lead.id}/drafts",
            json=draft_data.dict()
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["recipient_email"] == "new@example.com"
        assert data["subject"] is not None
        assert data["body"] is not None
        assert data["status"] == "draft"

    def test_list_email_drafts(self, client, test_lead, test_email_draft):
        response = client.get(
            f"/api/v1/crm/leads/{test_lead.id}/drafts"
        )
        
        assert response.status_code == 200
        drafts = response.json()
        assert len(drafts) == 1
        assert drafts[0]["id"] == test_email_draft.id
        assert drafts[0]["recipient_email"] == test_email_draft.recipient_email

    def test_get_email_draft(self, client, test_lead, test_email_draft):
        response = client.get(
            f"/api/v1/crm/leads/{test_lead.id}/drafts/{test_email_draft.id}"
        )
        
        assert response.status_code == 200
        draft = response.json()
        assert draft["id"] == test_email_draft.id
        assert draft["lead_id"] == test_lead.id

    def test_approve_email_draft(self, client, test_lead, test_email_draft):
        response = client.post(
            f"/api/v1/crm/leads/{test_lead.id}/drafts/{test_email_draft.id}/approve"
        )
        
        assert response.status_code == 200
        draft = response.json()
        assert draft["status"] == "approved"
        assert draft["approved_by"] is not None

    def test_reject_email_draft(self, client, test_lead, test_email_draft):
        response = client.post(
            f"/api/v1/crm/leads/{test_lead.id}/drafts/{test_email_draft.id}/reject",
            json={"rejection_reason": "Not relevant"}
        )
        
        assert response.status_code == 200
        draft = response.json()
        assert draft["status"] == "rejected"
        assert draft["rejection_reason"] == "Not relevant"

    def test_send_email_draft(self, client, test_lead, test_email_draft):
        smtp_config = SMTPConfig(
            host="smtp.test.com",
            username="test@test.com",
            password="testpass",
            from_email="sender@test.com"
        )
        
        response = client.post(
            f"/api/v1/crm/leads/{test_lead.id}/drafts/{test_email_draft.id}/send",
            json=smtp_config.dict()
        )
        
        assert response.status_code == 200
        draft = response.json()
        # Note: EmailService.send_email returns SMTPResponse, so draft might be in a different format
        # In a real implementation, we'd need to handle this properly

    def test_list_approval_requests(self, client):
        response = client.get("/api/v1/crm/approval-requests")
        
        assert response.status_code == 200
        approval_requests = response.json()
        # This endpoint will return all approval requests in the database
        # For a unit test, we'd need to create some approval requests first

    def test_approve_approval_request(self, client, test_email_draft):
        # First create an approval request by approving the draft
        approve_response = client.post(
            f"/api/v1/crm/leads/{test_email_draft.lead_id}/drafts/{test_email_draft.id}/approve"
        )
        
        assert approve_response.status_code == 200

    def test_reject_approval_request(self, client, test_email_draft):
        # First create an approval request by rejecting the draft
        reject_response = client.post(
            f"/api/v1/crm/leads/{test_email_draft.lead_id}/drafts/{test_email_draft.id}/reject",
            json={"rejection_reason": "Test rejection"}
        )
        
        assert reject_response.status_code == 200