#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.models.auth_models import Booking
from sqlmodel import select

session = next(get_session())

# Get recent pending bookings (these would be the ones shown in admin dashboard)
bookings = session.exec(
    select(Booking).where(Booking.status == "PENDING").order_by(Booking.created_at.desc()).limit(5)
).all()

print("=== RECENT PENDING BOOKINGS ===")
for b in bookings:
    has_coords = b.latitude is not None and b.longitude is not None
    print(f"\nBooking ID: {b.id}")
    print(f"  Customer: {b.customer_id}")
    print(f"  Location: {b.location or 'Not set'}")
    print(f"  Coordinates: {f'({b.latitude}, {b.longitude})' if has_coords else '❌ Missing'}")
    print(f"  Service: {b.service_type}")
    print(f"  Created: {b.created_at}")
