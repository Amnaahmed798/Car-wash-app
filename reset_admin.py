#!/usr/bin/env python3
"""
Script to reset the admin user with correct status
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select, delete
from src.database import engine
from src.models.auth_models import User, UserRole, UserStatus
from src.repositories.auth_repository import AuthRepository

def reset_admin_user():
    """Delete existing admin and create a new one with correct status"""
    with Session(engine) as session:
        # Delete any existing admin users
        admin_users = session.exec(
            select(User).where(User.role == UserRole.ADMIN)
        ).all()

        for admin_user in admin_users:
            session.delete(admin_user)
            print(f"Deleted existing admin user: {admin_user.email}")

        session.commit()
        print("Deleted all existing admin users")

        # Create new admin user with correct status
        admin_email = "admin@sandpiper.com"
        admin_password = "Admin@123"
        admin_full_name = "System Administrator"

        admin_user_data = User(
            email=admin_email,
            full_name=admin_full_name,
            role=UserRole.ADMIN,
            status=UserStatus.ADMIN_ACTIVE,  # Correct admin status
            email_verified=True,  # Admin accounts are verified by default
            password_hash=AuthRepository.get_password_hash(admin_password)
        )

        session.add(admin_user_data)
        session.commit()
        session.refresh(admin_user_data)

        print(f"Created new admin user with ID: {admin_user_data.id}")
        print(f"Email: {admin_user_data.email}")
        print(f"Status: {admin_user_data.status}")
        print(f"Email Verified: {admin_user_data.email_verified}")

if __name__ == "__main__":
    reset_admin_user()