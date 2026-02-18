#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.services.assignment_service import AssignmentService
from src.models.auth_models import Booking, BookingStatus
from sqlmodel import select
import json

session = next(get_session())

# Get a pending booking
bookings = session.exec(
    select(Booking).where(Booking.status == BookingStatus.PENDING).limit(1)
).all()

if bookings:
    booking = bookings[0]
    print(f"Testing with booking: {booking.id}")
    print(f"Location: {booking.location}")
    print(f"Coordinates: ({booking.latitude}, {booking.longitude})")
    print()

    import asyncio
    assignment_service = AssignmentService(session)
    result = asyncio.run(assignment_service.get_suggested_washers_response(booking.id))

    print("=== SUGGESTED WASHERS API RESPONSE ===")
    for idx, washer in enumerate(result['suggested_washers'], 1):
        print(f"\n{idx}. {washer['name']}")
        print(f"   Service Area: {washer['service_area']}")
        print(f"   Coordinates: ({washer['latitude']}, {washer['longitude']})")
        print(f"   Distance: {washer['distance_km']:.1f} km")
        print(f"   Available: {washer['is_available']}")

    print(f"\nTotal washers returned: {len(result['suggested_washers'])}")
else:
    print("No pending bookings found")
