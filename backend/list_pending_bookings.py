#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.models.auth_models import Booking, BookingStatus, User
from sqlmodel import select
from datetime import datetime

session = next(get_session())

# Get all pending bookings
pending = session.exec(
    select(Booking).where(Booking.status == BookingStatus.PENDING).order_by(Booking.created_at.desc())
).all()

print("=== PENDING BOOKINGS ===")
for b in pending:
    customer = session.get(User, b.customer_id)
    cust_name = customer.full_name if customer else "Unknown"
    print(f"\nBooking ID: {b.id}")
    print(f"  Customer: {cust_name}")
    print(f"  Location: {b.location}")
    print(f"  Coordinates: ({b.latitude}, {b.longitude})")
    print(f"  Created: {b.created_at}")

print(f"\nTotal pending: {len(pending)}")
