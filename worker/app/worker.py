import time
import logging
import os
from datetime import datetime
from sqlalchemy.orm import Session
from backend.app.models import Job, Business
from backend.app.database import SessionLocal
from worker.app.adapters.overpass import discover_businesses

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("leadops-worker")

def process_one_job(db: Session) -> bool:
    """
    Poll and process a single job from the queue.
    """
    job = db.query(Job).filter(Job.status == "queued").first()
    if not job:
        return False
        
    logger.info(f"Processing job {job.id} of type {job.type}")
    job.status = "running"
    job.started_at = datetime.utcnow()
    db.commit()
    
    try:
        if job.type == "discovery":
            payload = job.payload or {}
            city = payload.get("city")
            category = payload.get("category")
            
            if not city or not category:
                raise ValueError("City and category are required for discovery")
                
            businesses = discover_businesses(city, category)
            for b_data in businesses:
                existing = db.query(Business).filter(Business.osm_id == b_data["osm_id"]).first()
                if not existing:
                    business = Business(
                        osm_id=b_data["osm_id"],
                        osm_type=b_data["osm_type"],
                        name=b_data["name"],
                        category=b_data["category"],
                        website=b_data["website"],
                        phone=b_data["phone"],
                        address=b_data["address"],
                        latitude=b_data["latitude"],
                        longitude=b_data["longitude"]
                    )
                    db.add(business)
            db.commit()
            
        job.status = "succeeded"
        job.finished_at = datetime.utcnow()
        db.commit()
        return True
    except Exception as e:
        logger.error(f"Job {job.id} failed: {e}")
        job.status = "failed"
        job.error = str(e)
        job.finished_at = datetime.utcnow()
        db.commit()
        return True

def main():
    logger.info("LeadOps Worker Started")
    while True:
        try:
            with SessionLocal() as db:
                processed = process_one_job(db)
                if not processed:
                    time.sleep(2)
        except Exception as e:
            logger.error(f"Error in worker loop: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
