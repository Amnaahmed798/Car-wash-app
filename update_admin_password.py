#!/usr/bin/env python3
"""
Script to update the admin user's password in the database.
"""

import sys
import os
import asyncio
from datetime import datetime
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine
from src.models.auth_models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def update_admin_password():
    """Update the admin user's password in the database"""

    print("Updating admin user's password...")

    with Session(engine) as session:
        # Find the admin user
        admin_user = session.exec(
            select(User).where(User.email == "admin@sandpiper.com")
        ).first()

        if admin_user:
            print(f"Found admin user: {admin_user.email}")
            print(f"Current role: {admin_user.role}")
            print(f"Current status: {admin_user.status}")

            # Update the password
            new_hashed_password = pwd_context.hash("admin123")
            admin_user.password_hash = new_hashed_password
            admin_user.updated_at = datetime.utcnow()

            session.add(admin_user)
            session.commit()
            session.refresh(admin_user)

            print(f"✓ Updated admin user password")
            print(f"  - Email: {admin_user.email}")
            print(f"  - New password: admin123")
            print(f"  - Role: {admin_user.role}")
            print(f"  - Status: {admin_user.status}")
        else:
            print("No admin user found with email admin@sandpiper.com")

            # Let's see what users exist
            all_users = session.exec(select(User)).all()
            print(f"Found {len(all_users)} users in the database:")
            for user in all_users:
                print(f"  - {user.email} (ID: {user.id}, Role: {user.role}, Status: {user.status})")

if __name__ == "__main__":
    print("Updating admin user password...")
    asyncio.run(update_admin_password())
    print("Admin password update complete!")