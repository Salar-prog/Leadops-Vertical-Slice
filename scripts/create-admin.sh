#!/bin/bash
# Minimal bootstrap script to create the first admin user
export PYTHONPATH=$PYTHONPATH:$(pwd)/backend
python3 <<EOF
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash
import os

db = SessionLocal()
username = "admin"
password = os.getenv("ADMIN_PASSWORD", "admin123")

if not db.query(User).filter(User.username == username).first():
    user = User(username=username, hashed_password=get_password_hash(password))
    db.add(user)
    db.commit()
    print(f"User {username} created.")
else:
    print(f"User {username} already exists.")
db.close()
EOF
