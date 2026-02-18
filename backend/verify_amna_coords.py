#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

# Use the same import path as the backend to ensure we hit the same database
from src.database import get_session
from src.models.auth_models import User, UserRole
from sqlmodel import select

session = next(get_session())

# Get amna
amna = session.exec(select(User).where(User.full_name == 'amna')).first()
if amna:
    print(f"Amna's current coordinates from database:")
    print(f"  Latitude: {amna.latitude}")
    print(f"  Longitude: {amna.longitude}")
    print(f"  Service Area: {amna.service_area}")

    # Also check the booking location to compare
    from src.models.auth_models import Booking, BookingStatus
    bookings = session.exec(select(Booking).where(Booking.status == BookingStatus.PENDING).order_by(Booking.created_at.desc())).all()
    if bookings:
        booking = bookings[0]
    print(f"\nBooking location (most recent PENDING):")
    print(f"  Latitude: {booking.latitude}")
    print(f"  Longitude: {booking.longitude}")

    # Manual calculation
    from math import radians, sin, cos, sqrt, atan2
    R = 6371
    dlat = radians(amna.latitude - booking.latitude)
    dlon = radians(amna.longitude - booking.longitude)
    a = sin(dlat/2)**2 + cos(radians(booking.latitude)) * cos(radians(amna.latitude)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    distance = R * c
    print(f"\nManual calculation: {distance:.2f} km")

    # Check what the AssignmentService would return
    print("\n--- Checking AssignmentService output ---")
    from src.services.assignment_service import AssignmentService
    assignment_service = AssignmentService(session)
    import asyncio
    result = asyncio.run(assignment_service.get_suggested_washers_response(booking.id))
    for washer in result['suggested_washers']:
        if washer['name'] == 'amna':
            print(f"AssignmentService distance for amna: {washer['distance_km']:.1f} km")
            print(f"Coordinates returned: ({washer['latitude']}, {washer['longitude']})")
            break
else:
    print("Amna not found")
