#!/usr/bin/env python3
"""
Script to manually verify a user's email in the database
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User

def verify_user_email(email):
    """Manually verify a user's email"""
    with Session(engine) as session:
        # Find the user
        user = session.exec(
            select(User).where(User.email == email)
        ).first()

        if user:
            print(f"Current user status:")
            print(f"  Email: {user.email}")
            print(f"  Email Verified: {user.email_verified}")

            # Update the email_verified status
            user.email_verified = True
            session.add(user)
            session.commit()

            print(f"\nUser email verification status updated!")
            print(f"  Email: {user.email}")
            print(f"  Email Verified: {user.email_verified}")
            print(f"  Status: {user.status}")
            print(f"  Role: {user.role}")
        else:
            print(f"User with email '{email}' not found in the database")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python verify_user_email.py <email>")
        print("Example: python verify_user_email.py amnaahmed.9112@gmail.com")
        sys.exit(1)

    email = sys.argv[1]
    verify_user_email(email)