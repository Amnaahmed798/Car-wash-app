#!/usr/bin/env python3
"""
Script to clear the database and initialize it with sample services and pricing data for the car wash app.
This demonstrates the SQLModel with Neon PostgreSQL implementation.
"""

import asyncio
from sqlmodel import Session, SQLModel, create_engine, delete
from sqlalchemy import text
from src.models.database_models import Service, Pricing
from src.database import engine

def clear_and_create_sample_data():
    """Clear existing data and create sample services and pricing data"""
    with Session(engine) as session:
        # Clear existing data
        session.exec(delete(Pricing))
        session.exec(delete(Service))
        session.commit()
        print("Cleared existing data")

        # Create sample services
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

        import json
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
        print("You can now test the API endpoints with actual data.")

if __name__ == "__main__":
    print("Clearing and initializing sample data for the car wash service with SQLModel and Neon PostgreSQL...")
    clear_and_create_sample_data()
    print("Sample data initialization complete!")