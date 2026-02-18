#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
load_dotenv()

# Add current directory to path
sys.path.insert(0, '.')

from sqlmodel import create_engine, select, Session, SQLModel, Field
import uuid
from datetime import datetime
from typing import Optional
from enum import Enum
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB

# Define the enums and models we need
class UserRole(str, Enum):
    CUSTOMER = "CUSTOMER"
    WASHER = "WASHER"
    ADMIN = "ADMIN"

class UserStatus(str, Enum):
    # Customer statuses
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"

    # Washer statuses
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"

    # Admin statuses
    ADMIN_ACTIVE = "ADMIN_ACTIVE"

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True, max_length=255)
    full_name: str = Field(max_length=255)
    role: UserRole
    status: UserStatus
    email_verified: bool = Field(default=False)
    phone_number: Optional[str] = Field(default=None, max_length=20)
    cnic_id: Optional[str] = Field(default=None, max_length=50)
    service_area: Optional[str] = Field(default=None, max_length=100)
    vehicle_details: Optional[dict] = Field(default=None, sa_column=Column(JSONB))

class User(UserBase, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = Field(default=None)

def check_user_exists():
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./car_wash.db')  # Fallback to SQLite for testing
    engine = create_engine(DATABASE_URL)

    session = Session(bind=engine)
    try:
        # Check if the user exists
        user = session.exec(select(User).where(User.email == 'misbahahmed857@gmail.com')).first()
        if user:
            print(f'User found: {user.full_name} ({user.email})')
            print(f'User ID: {user.id}')
            print(f'Role: {user.role}')
            print(f'Status: {user.status}')
            print(f'Created at: {user.created_at}')
            print(f'Email verified: {user.email_verified}')
            print(f'Last login: {user.last_login}')

            # Update the user's email_verified field to True if it's False
            if not user.email_verified:
                user.email_verified = True
                session.add(user)
                session.commit()
                print(f'\nEmail verified status updated to True for user {user.email}')
            else:
                print(f'\nEmail already verified for user {user.email}')
        else:
            print('No user found with email: misbahahmed857@gmail.com')

        # Also show all users to get a complete picture
        print('\n--- All users in database ---')
        all_users = session.exec(select(User)).all()
        for u in all_users:
            print(f'{u.id} - {u.full_name} - {u.email} - {u.role} - {u.status} - Verified: {u.email_verified}')

    except Exception as e:
        print(f'Error querying database: {e}')
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    check_user_exists()