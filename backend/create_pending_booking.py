#!/usr/bin/env python3
"""
Script to create a test booking for the washer dashboard
"""

import os
import uuid
from sqlmodel import create_engine, Session
from dotenv import load_dotenv
from sqlalchemy import text
from datetime import datetime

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
            # If no customer exists, we'll create one
            customer_query = text("SELECT id, full_name FROM users WHERE role = 'CUSTOMER' LIMIT 1")
            customer_result = session.exec(customer_query).first()

            if customer_result:
                customer_id = customer_result[0]
                customer_name = customer_result[1]
                print(f"Using existing customer: {customer_name} ({customer_id})")
            else:
                # Create a test customer
                customer_id = str(uuid.uuid4())
                customer_email = "test.customer@example.com"
                customer_name = "Test Customer"

                insert_customer = text("""
                    INSERT INTO users (id, email, full_name, role, status, email_verified, password_hash, created_at, updated_at)
                    VALUES (:id, :email, :full_name, 'CUSTOMER', 'ACTIVE', true, '$2b$12$test_hash_for_testing', NOW(), NOW())
                """)

                session.exec(insert_customer, {
                    "id": customer_id,
                    "email": customer_email,
                    "full_name": customer_name
                })

                print(f"Created test customer: {customer_name} ({customer_id})")

            # Create a test booking with PENDING status
            booking_id = str(uuid.uuid4())
            insert_booking = text("""
                INSERT INTO bookings (
                    id, customer_id, service_type, vehicle_type, status,
                    booking_date, total_amount, team_size, created_at, updated_at
                ) VALUES (
                    :id, :customer_id, :service_type, :vehicle_type, :status,
                    NOW(), :total_amount, :team_size, NOW(), NOW()
                )
            """)

            session.exec(insert_booking, {
                "id": booking_id,
                "customer_id": customer_id,
                "service_type": "Exterior Wash",
                "vehicle_type": "sedan",
                "status": "PENDING",
                "total_amount": 35.00,
                "team_size": 1
            })

            session.commit()

            print(f"✅ Successfully created test booking with ID: {booking_id}")
            print(f"   Status: PENDING")
            print(f"   Service: Exterior Wash")
            print(f"   Vehicle: sedan")
            print(f"   Total: $35.00")
            print(f"   Team Size: 1")

            return True

    except Exception as e:
        print(f"✗ Error creating test booking: {e}")
        return False

if __name__ == "__main__":
    print("Creating a test booking for the washer dashboard...")
    success = create_test_booking()

    if success:
        print("\n🎉 Test booking created successfully!")
        print("You should now see this booking in the washer dashboard under 'Available Jobs'.")
    else:
        print("\n❌ Failed to create test booking!")
        print("Please check your database configuration and try again.")