#!/usr/bin/env python3
import sys
import os

# Change to backend directory
os.chdir('/home/misbah/projects/car_wash/backend')
sys.path.insert(0, 'src')

from database import get_session
from models.booking_models import Booking, BookingAssignment
from models.auth_models import User
import uuid

session = get_session()
booking_id = uuid.UUID('a574c218-b9cb-4c19-8b29-ccc142a38919')

booking = session.get(Booking, booking_id)
if booking:
    print(f'Booking found: {booking.id}')
    print(f'Status: {booking.status}, team_size: {booking.team_size}')
    assignments = session.query(BookingAssignment).filter(BookingAssignment.booking_id == booking.id).all()
    print(f'Number of assignments: {len(assignments)}')
    for a in assignments:
        print(f'  Assignment ID: {a.id}')
        print(f'    washer_id: {a.washer_id}')
        print(f'    status: {a.status}')
        print(f'    assigned_at: {a.assigned_at}')
        # Check if washer user exists
        from models.auth_models import User
        user = session.get(User, a.washer_id)
        if user:
            print(f'    Washer name: {user.full_name}, service_area: {user.service_area}')
        else:
            print(f'    Washer user NOT FOUND for ID: {a.washer_id}')
else:
    print('Booking not found!')
session.close()
