#!/usr/bin/env python3
"""
Script to check if admin user exists and has correct status for login
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User, UserRole

def check_admin_user():
    """Check if admin user exists and has correct status"""
    with Session(engine) as session:
        # Check if any admin user exists
        existing_admin = session.exec(
            select(User).where(User.role == UserRole.ADMIN)
        ).first()

        if existing_admin:
            print(f"Admin user found:")
            print(f"  ID: {existing_admin.id}")
            print(f"  Email: {existing_admin.email}")
            print(f"  Full Name: {existing_admin.full_name}")
            print(f"  Status: {existing_admin.status}")
            print(f"  Email Verified: {existing_admin.email_verified}")
            print(f"  Role: {existing_admin.role}")
        else:
            print("No admin user found in the database")

if __name__ == "__main__":
    check_admin_user()