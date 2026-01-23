#!/usr/bin/env python3
"""
Script to create an admin user account directly in the database.
"""

import sys
import os
import asyncio
import uuid
from datetime import datetime
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User, UserRole, UserStatus
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_admin_user():
    """Create an admin user account directly in the database"""

    print("Creating an admin user account...")

    with Session(engine) as session:
        # Check if admin user already exists
        existing_users = session.exec(select(User)).all()
        print(f"Found {len(existing_users)} existing users")

        # Create a new admin user
        hashed_password = pwd_context.hash("admin123")
        admin_user = User(
            id=uuid.uuid4(),
            email="admin@sandpiper.com",
            password_hash=hashed_password,
            full_name="System Administrator",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            email_verified=True,
            phone_number="+1234567890",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        session.add(admin_user)
        session.commit()
        session.refresh(admin_user)

        print(f"✓ Created admin user: {admin_user.email}")
        print(f"  - ID: {admin_user.id}")
        print(f"  - Full Name: {admin_user.full_name}")
        print(f"  - Role: {admin_user.role}")
        print(f"  - Status: {admin_user.status}")
        print(f"  - Is Verified: {admin_user.email_verified}")

        print("\nAdmin credentials:")
        print("  Email: admin@sandpiper.com")
        print("  Password: admin123")

if __name__ == "__main__":
    print("Creating admin user...")
    asyncio.run(create_admin_user())
    print("Admin user creation complete!")