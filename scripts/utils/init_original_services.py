#!/usr/bin/env python3
"""
Script to initialize the database with the original static services for the car wash app.
This will replace the current services with the exact ones from the original static data.
"""

import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from backend.src.database import engine, create_db_and_tables
from backend.src.services.service_catalog_service import ServiceCatalogService
from backend.src.models.database_models import Service, ServiceCreate, Pricing
import json

async def create_original_services():
    """Create the original static services in the database"""

    # Define the original static services
    original_services = [
        {
            "slug": "car-washing",
            "name": "Car Washing",
            "description": "Professional car washing and detailing",
            "category": "automotive",
            "icon": "Car",
            "is_active": True
        },
        {
            "slug": "deep-cleaning",
            "name": "Deep Cleaning",
            "description": "Thorough deep cleaning for homes and offices",
            "category": "cleaning",
            "icon": "Broom",
            "is_active": True
        },
        {
            "slug": "gardening",
            "name": "Gardening",
            "description": "Lawn care and garden maintenance services",
            "category": "outdoor",
            "icon": "Leaf",
            "is_active": True
        },
        {
            "slug": "house-cleaning",
            "name": "House Cleaning",
            "description": "Regular house cleaning and maintenance",
            "category": "cleaning",
            "icon": "Home",
            "is_active": True
        },
        {
            "slug": "window-cleaning",
            "name": "Window Cleaning",
            "description": "Professional window and glass cleaning",
            "category": "cleaning",
            "icon": "Droplets",
            "is_active": True
        },
        {
            "slug": "waterless-wash",
            "name": "Waterless Wash",
            "description": "Eco-friendly cleaning without water",
            "category": "eco-friendly",
            "icon": "Magic",
            "is_active": True
        }
    ]

    # Define default pricing based on service slug
    service_pricing_map = {
        'car-washing': {
            'sedan': 50.00,
            'suv': 65.00,
            'hatchback': 45.00,
            'bike': 30.00
        },
        'deep-cleaning': {
            'sedan': 80.00,
            'suv': 100.00,
            'hatchback': 70.00,
            'bike': 40.00
        },
        'gardening': {
            'sedan': 120.00,
            'suv': 150.00,
            'hatchback': 100.00,
            'bike': 70.00
        },
        'house-cleaning': {
            'sedan': 100.00,
            'suv': 120.00,
            'hatchback': 90.00,
            'bike': 60.00
        },
        'window-cleaning': {
            'sedan': 40.00,
            'suv': 50.00,
            'hatchback': 35.00,
            'bike': 25.00
        },
        'waterless-wash': {
            'sedan': 60.00,
            'suv': 75.00,
            'hatchback': 55.00,
            'bike': 35.00
        }
    }

    print("Initializing database with original static services and pricing...")

    # Create tables first
    create_db_and_tables()

    with Session(engine) as session:
        # Delete all existing services and pricing first
        print("Removing existing services and pricing...")
        existing_pricing = session.exec(select(Pricing)).all()
        for pricing in existing_pricing:
            session.delete(pricing)

        existing_services = session.exec(select(Service)).all()
        for service in existing_services:
            session.delete(service)
        session.commit()
        print(f"Removed {len(existing_services)} existing services and {len(existing_pricing)} existing pricing records")

        # Create the original static services
        service_catalog_service = ServiceCatalogService()

        for service_data in original_services:
            service_create = ServiceCreate(
                slug=service_data["slug"],
                name=service_data["name"],
                description=service_data["description"],
                category=service_data["category"],
                icon=service_data["icon"],
                is_active=service_data["is_active"],
                service_type="main_service"  # Mark as main service
            )

            try:
                service = await service_catalog_service.create_service(session, service_create)
                print(f"✓ Created service: {service.name}")

                # Create pricing for the new service
                pricing = service_pricing_map.get(service.slug, {
                    'sedan': 55.00,
                    'suv': 70.00,
                    'hatchback': 50.00,
                    'bike': 35.00
                })

                # Create new pricing record
                new_pricing = Pricing(
                    service_id=service.id,
                    prices=json.dumps(pricing)
                )

                session.add(new_pricing)
                print(f"  ✓ Added pricing for: {service.name}")

            except ValueError as e:
                print(f"⚠ Service creation failed: {service_data['name']} - {e}")

        session.commit()
        print(f"\nSuccessfully created {len(original_services)} original static services with pricing!")
        print("The frontend will now display these exact services with the same UI and images as before.")
        print("Admins can still manage these services through the admin panel.")


if __name__ == "__main__":
    print("Initializing database with original static services and pricing...")
    asyncio.run(create_original_services())
    print("Service initialization complete!")