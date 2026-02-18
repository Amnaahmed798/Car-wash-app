#!/usr/bin/env python3
"""Debug script to check booking data"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from sqlmodel import create_engine, Session, select
from src.models.auth_models import User, Booking
from src.models.booking_assignment import BookingAssignment
from src.database import DATABASE_URL
import uuid

def debug_booking(booking_id_str):
    """Debug a specific booking"""
    engine = create_engine(DATABASE_URL)

    with Session(engine) as session:
        try:
            # Convert string to UUID
            booking_id = uuid.UUID(booking_id_str)

            # Get the booking
            booking = session.get(Booking, booking_id)
            if not booking:
                print(f"Booking with ID {booking_id} not found")
                return

            print(f"=== Booking Details for {booking_id} ===")
            print(f"ID: {booking.id}")
            print(f"Customer ID: {booking.customer_id}")
            print(f"Washer ID: {booking.washer_id}")
            print(f"Team Size: {booking.team_size}")
            print(f"Service Type: {booking.service_type}")
            print(f"Vehicle Type: {booking.vehicle_type}")
            print(f"Status: {booking.status}")
            print(f"Booking Date: {booking.booking_date}")
            print(f"Total Amount: {booking.total_amount}")
            print(f"Selected Services: {booking.selected_services}")
            print()

            # Get customer information
            if booking.customer_id:
                customer = session.get(User, booking.customer_id)
                if customer:
                    print(f"=== Customer Details ===")
                    print(f"Full Name: {customer.full_name}")
                    print(f"Phone Number: {customer.phone_number}")
                    print(f"Service Area: {customer.service_area}")
                    print(f"Vehicle Details: {customer.vehicle_details}")
                    print()
                else:
                    print("=== Customer Details ===")
                    print("Customer not found in database")
                    print()

            # Get booking assignments
            assignments = session.exec(
                select(BookingAssignment)
                .where(BookingAssignment.booking_id == booking.id)
            ).all()

            print(f"=== Assignment Details ===")
            print(f"Number of assignments: {len(assignments)}")
            for assignment in assignments:
                print(f"  Washer ID: {assignment.washer_id}")
                print(f"  Status: {assignment.status}")

                # Get washer details
                washer = session.get(User, assignment.washer_id)
                if washer:
                    print(f"  Washer Name: {washer.full_name}")
                else:
                    print(f"  Washer not found")
            print()

        except Exception as e:
            print(f"Error debugging booking: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python debug_booking.py <booking_id>")
        print("Example: python debug_booking.py ec5855f4-00f7-469f-81ed-3219c2540e6d")
        sys.exit(1)

    booking_id = sys.argv[1]
    debug_booking(booking_id)