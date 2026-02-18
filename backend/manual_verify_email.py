#!/usr/bin/env python3
"""
Manual script to verify email for a specific user
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from sqlmodel import create_engine, Session, select
from src.models.auth_models import User
from src.config.settings import DATABASE_URL
import uuid

def manual_verify_email(email_address):
    """Manually verify email for a user"""

    # Create database engine
    engine = create_engine(DATABASE_URL)

    with Session(engine) as session:
        # Find user by email
        user = session.exec(select(User).where(User.email == email_address)).first()

        if not user:
            print(f"User with email {email_address} not found!")
            return False

        print(f"Found user: {user.full_name} ({user.email}) - Current email_verified: {user.email_verified}")

        if user.email_verified:
            print("Email is already verified!")
            return True

        # Update email_verified status
        user.email_verified = True
        session.add(user)
        session.commit()

        print(f"Successfully verified email for {user.full_name} ({user.email})")
        return True

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python manual_verify_email.py <email_address>")
        sys.exit(1)

    email = sys.argv[1]
    success = manual_verify_email(email)

    if success:
        print("Email verification completed successfully!")
    else:
        print("Email verification failed!")
        sys.exit(1)