"""
Script to create an initial Ops user for testing
Run this script to create an ops user that can upload files
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, User
from app.auth import get_password_hash

def create_ops_user():
    db = SessionLocal()
    
    # Check if ops user already exists
    existing_user = db.query(User).filter(
        User.email == "ops@example.com",
        User.user_type == "ops"
    ).first()
    
    if existing_user:
        print("Ops user already exists!")
        return
    
    # Create ops user
    ops_user = User(
        email="ops@example.com",
        hashed_password=get_password_hash("password123"),
        user_type="ops",
        is_verified=True  # Ops users don't need email verification
    )
    
    db.add(ops_user)
    db.commit()
    db.refresh(ops_user)
    
    print("Ops user created successfully!")
    print("Email: ops@example.com")
    print("Password: opspassword123")
    print("User Type: ops")
    
    db.close()

if __name__ == "__main__":
    create_ops_user()
