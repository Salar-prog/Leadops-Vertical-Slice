import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash

client = TestClient(app)

def test_login_and_me():
    # Setup test user
    db = SessionLocal()
    db.query(User).filter(User.username == "testadmin").delete()
    db.commit()
    
    user = User(username="testadmin", hashed_password=get_password_hash("testpass"))
    db.add(user)
    db.commit()
    db.close()

    # Test login
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testadmin", "password": "testpass"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]

    # Test me endpoint
    res_me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res_me.status_code == 200
    assert res_me.json()["username"] == "testadmin"
