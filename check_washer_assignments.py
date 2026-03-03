#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, '/home/misbah/projects/car_wash/backend/src')
os.chdir('/home/misbah/projects/car_wash/backend/src')

from database import create_db_and_tables, SessionLocal
from models.auth_models import User
from models.booking_assignment import BookingAssignment
from sqlmodel import select

session = SessionLocal()

# Find all washers
washers = session.exec(select(User).where(User.role == "WASHER")).all()
print(f"Found {len(washers)} washers:")
for w in washers:
    print(f"  - {w.email} (ID: {w.id}, Status: {w.status})")

# Check assignments
assignments = session.exec(select(BookingAssignment)).all()
print(f"\nFound {len(assignments)} booking assignments:")
for a in assignments:
    print(f"  - Booking {a.booking_id} -> Washer {a.washer_id} (Status: {a.status})")

session.close()
