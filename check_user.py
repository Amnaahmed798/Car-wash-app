#!/usr/bin/env python3
"""
Script to check if a specific user exists in the database and their status
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User

def check_user(email):
    """Check if a specific user exists and has correct status"""
    with Session(engine) as session:
        # Check if the specific user exists
        user = session.exec(
            select(User).where(User.email == email)
        ).first()

        if user:
            print(f"User found:")
            print(f"  ID: {user.id}")
            print(f"  Email: {user.email}")
            print(f"  Full Name: {user.full_name}")
            print(f"  Status: {user.status}")
            print(f"  Email Verified: {user.email_verified}")
            print(f"  Role: {user.role}")
            print(f"  Phone Number: {user.phone_number}")
            print(f"  Created At: {user.created_at}")
            print(f"  Last Login: {user.last_login}")
        else:
            print(f"User with email '{email}' not found in the database")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python check_user.py <email>")
        print("Example: python check_user.py amnaahmed.9112@gmail.com")
        sys.exit(1)

    email = sys.argv[1]
    check_user(email)