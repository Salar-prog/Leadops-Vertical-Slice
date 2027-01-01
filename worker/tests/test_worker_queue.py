import pytest
import respx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models import Base, Job, Business
from worker.app.worker import process_one_job

@pytest.fixture
def test_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@respx.mock
def test_process_discovery_job(test_db):
    # Mock Overpass response
    respx.post("https://overpass-api.de/api/interpreter").respond(
        json={
            "elements": [
                {
                    "type": "node",
                    "id": 100,
                    "tags": {"name": "Test Cafe", "amenity": "cafe"}
                }
            ]
        }
    )
    
    # Create a discovery job
    job = Job(
        type="discovery",
        payload={"city": "Pune", "category": "cafe"},
        status="queued"
    )
    test_db.add(job)
    test_db.commit()
    
    # Process the job
    processed = process_one_job(test_db)
    
    assert processed is True
    test_db.refresh(job)
    assert job.status == "succeeded"
    
    # Check that business was created
    businesses = test_db.query(Business).all()
    assert len(businesses) == 1
    assert businesses[0].name == "Test Cafe"
