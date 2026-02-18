#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.models.auth_models import Booking, BookingStatus, User
from sqlmodel import select
import json

session = next(get_session())

# Get the most recent bookings
bookings = session.exec(select(Booking).order_by(Booking.updated_at.desc()).limit(10)).all()

print("=== RECENT BOOKINGS ===")
for b in bookings:
    # Get customer name
    customer = session.get(User, b.customer_id)
    customer_name = customer.full_name if customer else "Unknown"

    # Get assignments
    from src.models.booking_assignment import BookingAssignment, BookingAssignmentStatus
    assignments = session.exec(
        select(BookingAssignment).where(BookingAssignment.booking_id == b.id)
    ).all()

    assigned_washers = []
    for a in assignments:
        washer = session.get(User, a.washer_id)
        if washer:
            assigned_washers.append(f"{washer.full_name} ({a.status.value})")

    print(f"\nBooking ID: {b.id}")
    print(f"  Customer: {customer_name}")
    print(f"  Status: {b.status.value}")
    print(f"  Service: {b.service_type}")
    print(f"  Updated: {b.updated_at}")
    print(f"  Assigned Washers: {', '.join(assigned_washers) if assigned_washers else 'None'}")

print("\n=== SUMMARY ===")
print(f"Total bookings: {len(bookings)}")
status_counts = {}
for b in bookings:
    status = b.status.value
    status_counts[status] = status_counts.get(status, 0) + 1
print("Status counts:", json.dumps(status_counts, indent=2))
