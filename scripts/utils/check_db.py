#!/usr/bin/env python3
"""
Script to check which database is being used and verify admin user
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User, UserRole
import os

def check_database_and_admin():
    """Check which database is being used and if admin user exists"""
    print(f"DATABASE_URL being used: {os.getenv('DATABASE_URL', 'Not set')}")

    with Session(engine) as session:
        # Check if any admin user exists
        existing_admin = session.exec(
            select(User).where(User.role == UserRole.ADMIN)
        ).first()

        if existing_admin:
            print(f"Admin user found in database:")
            print(f"  ID: {existing_admin.id}")
            print(f"  Email: {existing_admin.email}")
            print(f"  Full Name: {existing_admin.full_name}")
            print(f"  Status: {existing_admin.status}")
            print(f"  Email Verified: {existing_admin.email_verified}")
            print(f"  Role: {existing_admin.role}")
        else:
            print("No admin user found in the connected database")

if __name__ == "__main__":
    check_database_and_admin()