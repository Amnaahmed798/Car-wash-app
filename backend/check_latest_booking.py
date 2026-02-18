#!/usr/bin/env python3
import sys
sys.path.append('/home/misbah/projects/car_wash/backend')

from src.database import get_session
from src.models.auth_models import Booking
from sqlmodel import select

session = next(get_session())

# Get latest booking
bookings = session.exec(select(Booking).order_by(Booking.created_at.desc())).all()
if bookings:
    booking = bookings[0]
    print(f'Latest booking location: {booking.location}')
    print(f'Coordinates: ({booking.latitude}, {booking.longitude})')
    print(f'Service: {booking.service_type}')
    print(f'Customer: {booking.customer_id}')
else:
    print('No bookings found')
