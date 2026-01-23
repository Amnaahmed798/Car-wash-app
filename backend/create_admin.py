#!/usr/bin/env python3
"""
Script to create an initial admin user in the database.
This script should be run once during initial setup to create the first admin account.
"""

import os
import sys
from sqlmodel import Session, select
from dotenv import load_dotenv
from src.models.auth_models import User, UserRole, UserStatus
from src.repositories.auth_repository import AuthRepository

# Load environment variables
load_dotenv()

# Add the project root to the path so we can import from src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.database import create_db_and_tables, engine


def create_initial_admin():
    """Create an initial admin user if no admin exists"""

    # Create database tables if they don't exist
    create_db_and_tables()

    with Session(engine) as session:
        # Check if any admin user already exists
        existing_admin = session.exec(
            select(User).where(User.role == UserRole.ADMIN)
        ).first()

        if existing_admin:
            print(f"Admin user already exists with email: {existing_admin.email}")
            print("Skipping admin creation.")
            return

        # Get admin credentials from environment variables or use defaults
        admin_email = os.getenv("ADMIN_EMAIL", "admin@sandpiper.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin@123")
        admin_full_name = os.getenv("ADMIN_FULL_NAME", "System Administrator")

        print(f"Creating initial admin user...")
        print(f"Email: {admin_email}")
        print(f"Password: {admin_password} (change this immediately after first login)")

        # Create admin user data
        admin_user_data = User(
            email=admin_email,
            full_name=admin_full_name,
            role=UserRole.ADMIN,
            status=UserStatus.ADMIN_ACTIVE,  # Set to ADMIN_ACTIVE for admin users
            email_verified=True,  # Admin accounts are verified by default
            password_hash=AuthRepository.get_password_hash(admin_password)
        )

        # Add the admin user to the database
        session.add(admin_user_data)
        session.commit()
        session.refresh(admin_user_data)

        print(f"Admin user created successfully with ID: {admin_user_data.id}")
        print("IMPORTANT: Change the default password immediately after first login!")


if __name__ == "__main__":
    create_initial_admin()