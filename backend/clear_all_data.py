#!/usr/bin/env python3
"""
Script to clear ALL data from the database including users, services, pricing, verifications, and bookings.
This will reset the entire database to a completely empty state.
"""

import asyncio
from sqlmodel import Session, SQLModel, create_engine, delete
from sqlalchemy import text
from src.models.database_models import Service, Pricing
from src.models.auth_models import User, Verification, Booking
from src.database import engine


def clear_all_data():
    """Clear ALL data from all tables in the database"""
    with Session(engine) as session:
        # Clear data in the correct order to respect foreign key constraints
        print("Clearing booking data...")
        session.exec(delete(Booking))
        session.commit()
        print("Cleared booking data")

        print("Clearing verification data...")
        session.exec(delete(Verification))
        session.commit()
        print("Cleared verification data")

        print("Clearing pricing data...")
        session.exec(delete(Pricing))
        session.commit()
        print("Cleared pricing data")

        print("Clearing service data...")
        session.exec(delete(Service))
        session.commit()
        print("Cleared service data")

        print("Clearing user data...")
        session.exec(delete(User))
        session.commit()
        print("Cleared user data")

        print("\nSuccessfully cleared ALL data from the database!")
        print("The database is now completely empty.")


def clear_and_create_sample_data():
    """Clear existing data and create sample services and pricing data"""
    from src.models.database_models import Service, Pricing
    from src.models.auth_models import User, Verification, Booking

    with Session(engine) as session:
        # Clear data in the correct order to respect foreign key constraints
        print("Clearing all existing data...")
        session.exec(delete(Booking))
        session.exec(delete(Verification))
        session.exec(delete(Pricing))
        session.exec(delete(Service))
        session.exec(delete(User))
        session.commit()
        print("Cleared all existing data")

        # Create sample services first
        import json

        services_data = [
            {
                "slug": "basic-wash",
                "name": "Basic Wash",
                "description": "Exterior wash and dry",
                "category": "exterior",
                "icon": "🚗",
                "is_active": True
            },
            {
                "slug": "premium-wash",
                "name": "Premium Wash",
                "description": "Exterior wash, interior vacuum, and tire dressing",
                "category": "full-service",
                "icon": "✨",
                "is_active": True
            },
            {
                "slug": "deluxe-wash",
                "name": "Deluxe Wash",
                "description": "Premium wash plus wax and interior detailing",
                "category": "full-service",
                "icon": "💎",
                "is_active": True
            },
            {
                "slug": "seat-cleaning",
                "name": "Seat Cleaning",
                "description": "Deep clean seats and upholstery",
                "category": "interior",
                "icon": " salon ",  # Changed from emoji to text to avoid encoding issues
                "is_active": True
            },
            {
                "slug": "carpet-detailing",
                "name": "Carpet Detailing",
                "description": "Clean and refresh carpets and mats",
                "category": "interior",
                "icon": "🧼",
                "is_active": True
            }
        ]

        created_services = []
        for service_data in services_data:
            service = Service(**service_data)
            session.add(service)
            session.commit()
            session.refresh(service)
            created_services.append(service)
            print(f"Created service: {service.name} (ID: {service.id})")

        # Create sample pricing data
        pricing_data = [
            {"sedan": 899.00, "suv": 1099.00, "hatchback": 799.00, "bike": 499.00},
            {"sedan": 1299.00, "suv": 1599.00, "hatchback": 1199.00, "bike": 699.00},
            {"sedan": 1599.00, "suv": 1899.00, "hatchback": 1499.00, "bike": 899.00},
            {"sedan": 1099.00, "suv": 1299.00, "hatchback": 999.00, "bike": 599.00},
            {"sedan": 899.00, "suv": 1099.00, "hatchback": 799.00, "bike": 499.00}
        ]

        for i, prices in enumerate(pricing_data):
            pricing = Pricing(
                service_id=created_services[i].id,
                prices=json.dumps(prices)
            )
            session.add(pricing)
            session.commit()
            session.refresh(pricing)
            print(f"Created pricing for service ID: {pricing.service_id}")

        print(f"\nSuccessfully created {len(created_services)} services and {len(pricing_data)} pricing records!")
        print("Database is now clean with fresh sample data.")


if __name__ == "__main__":
    print("Choose an option:")
    print("1. Clear ALL data (empty database)")
    print("2. Clear ALL data and create fresh sample data")

    choice = input("Enter your choice (1 or 2): ").strip()

    if choice == "1":
        print("\nClearing ALL data from the database...")
        clear_all_data()
        print("All data cleared successfully!")
    elif choice == "2":
        print("\nClearing ALL data and creating fresh sample data...")
        clear_and_create_sample_data()
        print("Database cleared and reinitialized with fresh sample data!")
    else:
        print("Invalid choice. Please run the script again and enter 1 or 2.")