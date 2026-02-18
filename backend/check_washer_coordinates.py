#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.models.auth_models import User, UserRole
from sqlmodel import select

session = next(get_session())

# Get all washers
washers = session.exec(
    select(User).where(User.role == UserRole.WASHER)
).all()

print("=== WASHER LOCATIONS ===")
for w in washers:
    has_coords = w.latitude is not None and w.longitude is not None
    print(f"\nWasher: {w.full_name}")
    print(f"  Service Area: {w.service_area or 'Not set'}")
    print(f"  Coordinates: {f'({w.latitude}, {w.longitude})' if has_coords else '❌ Missing'}")
    print(f"  Email: {w.email}")
    print(f"  ID: {w.id}")

print(f"\nTotal washers: {len(washers)}")
print(f"With coordinates: {sum(1 for w in washers if w.latitude and w.longitude)}")
print(f"Without coordinates: {sum(1 for w in washers if not w.latitude or not w.longitude)}")
