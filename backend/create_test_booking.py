#!/usr/bin/env python3
"""
Script to create a test booking in the database
"""

import os
import uuid
from sqlmodel import create_engine, Session, select
from dotenv import load_dotenv
from datetime import datetime, timedelta
from src.models.booking_model import Booking, BookingStatus
from src.models.user_model import User

# Load environment variables
load_dotenv()

def create_test_booking():
    """Create a test booking in the database"""

    # Get database URL from environment
    database_url = os.getenv("DATABASE_URL", os.getenv("NEON_DATABASE_URL"))

    if not database_url:
        print("Error: DATABASE_URL or NEON_DATABASE_URL environment variable not set")
        print("Please set the database URL in your .env file")
        return False

    print(f"Connecting to database: {database_url.replace('@', '***@')[:50]}...")

    try:
        engine = create_engine(database_url)

        with Session(engine) as session:
            # Find an existing customer user to associate with the booking
            customer_user = session.exec(select(User).where(User.role == "customer")).first()

            if not customer_user:
                print("No customer user found. Creating a test customer...")
                # Create a test customer if none exists
                test_customer = User(
                    id=uuid.uuid4(),
                    email="test.customer@example.com",
                    name="Test Customer",
                    role="customer",
                    phone="123-456-7890",
                    password_hash="$2b$12$dummy_hash_for_testing_purposes_only"  # dummy hash
                )
                session.add(test_customer)
                session.commit()
                session.refresh(test_customer)
                customer_user = test_customer

            # Create a test booking
            test_booking = Booking(
                id=uuid.uuid4(),
                customer_id=customer_user.id,
                vehicle_type="car",
                location="Test Location",
                date=datetime.now().date(),
                time_slot="10:00-12:00",
                status=BookingStatus.PENDING,
                total_price=50.0,
                created_at=datetime.utcnow()
            )

            session.add(test_booking)
            session.commit()

            print(f"✅ Successfully created test booking with ID: {test_booking.id}")
            print(f"   Status: {test_booking.status}")
            print(f   "Customer: {customer_user.name} ({customer_user.email})")
            print(f"   Location: {test_booking.location}")
            print(f"   Date: {test_booking.date}")
            print(f"   Time: {test_booking.time_slot}")

            return True

    except Exception as e:
        print(f"✗ Error creating test booking: {e}")
        print("\nThis error might occur because:")
        print("- The database server is not accessible")
        print("- Invalid database credentials in your .env file")
        print("- The database doesn't exist yet")
        return False

if __name__ == "__main__":
    print("Creating a test booking...")
    success = create_test_booking()

    if success:
        print("\n🎉 Test booking created successfully!")
        print("You should now see this booking in the washer dashboard.")
    else:
        print("\n❌ Failed to create test booking!")
        print("Please check your database configuration and try again.")