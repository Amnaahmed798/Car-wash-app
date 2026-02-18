#!/usr/bin/env python3
"""
Script to update washer vehicle information in the database directly
"""

import sys
import os
import uuid
from sqlmodel import Session, select
from sqlalchemy import create_engine, text
import json

# Add the current directory to Python path to allow imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Import only the engine and enums from the actual modules
from src.database import engine
from src.models.auth_models import UserRole

def update_washer_vehicle_info(email: str, vehicle_details: dict):
    """
    Directly update the vehicle details for a washer in the database
    """
    print(f"Updating vehicle details for washer with email: {email}")

    # Create database session
    with Session(engine) as session:
        # Execute raw SQL to find the washer by email
        from src.models.auth_models import User
        statement = select(User).where(User.email == email, User.role == UserRole.WASHER)
        result = session.exec(statement)
        washer = result.first()

        if not washer:
            print(f"Error: Washer with email '{email}' not found")
            return False

        print(f"Found washer: {washer.full_name} (ID: {washer.id})")

        # Update vehicle details
        current_vehicle_details = washer.vehicle_details or {}

        # Merge the new details with existing ones, ensuring consistent field names
        updated_vehicle_details = {
            "vehicle_type": vehicle_details.get("vehicle_type") or current_vehicle_details.get("vehicle_type") or current_vehicle_details.get("make") or "Van",
            "vehicle_model": vehicle_details.get("vehicle_model") or current_vehicle_details.get("vehicle_model") or current_vehicle_details.get("model") or "Toyota Hiace",
            "license_plate": vehicle_details.get("license_plate") or current_vehicle_details.get("license_plate") or "918727",
            "equipment": vehicle_details.get("equipment") or current_vehicle_details.get("equipment") or ["Pressure washer", "Vacuum cleaner", "Cleaning supplies"]
        }

        washer.vehicle_details = updated_vehicle_details

        # Commit the changes
        session.add(washer)
        session.commit()

        print("Vehicle details updated successfully!")
        print(f"Updated vehicle details: {json.dumps(updated_vehicle_details, indent=2)}")

        return True

def list_all_washers():
    """
    List all washers in the database
    """
    from src.models.auth_models import User
    with Session(engine) as session:
        statement = select(User).where(User.role == UserRole.WASHER)
        result = session.exec(statement)
        washers = result.all()

        if not washers:
            print("No washers found in the database")
            return

        print("\nWashers in the database:")
        for washer in washers:
            print(f"- ID: {washer.id}")
            print(f"  Email: {washer.email}")
            print(f"  Name: {washer.full_name}")
            print(f"  Status: {washer.status}")
            print(f"  Vehicle Details: {washer.vehicle_details}")
            print()

if __name__ == "__main__":
    # Update the washer with the license plate 918727
    email = "zohrazulfiqar759@gmail.com"

    # Define complete vehicle details
    vehicle_details = {
        "vehicle_type": "Van",
        "vehicle_model": "Toyota Hiace",
        "license_plate": "918727",
        "equipment": ["Pressure washer", "Vacuum cleaner", "Cleaning supplies", "Microfiber towels", "Glass cleaner"]
    }

    print("Updating washer vehicle information...")
    success = update_washer_vehicle_info(email, vehicle_details)
    if success:
        print("\nVerification - Checking updated washer info:")
        list_all_washers()
    else:
        print("Failed to update washer information")
        sys.exit(1)