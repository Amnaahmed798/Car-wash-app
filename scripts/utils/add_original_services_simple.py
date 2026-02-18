#!/usr/bin/env python3
"""
Simple script to add the original static services to the database.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select
from src.database import engine, create_db_and_tables
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import Service, ServiceCreate

def add_original_services():
    """Add the original static services to the database if they don't exist"""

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

    print("Adding original static services to the database...")

    # Create tables first
    create_db_and_tables()

    with Session(engine) as session:
        # Check what services already exist
        existing_services = session.exec(select(Service)).all()
        existing_slugs = [s.slug for s in existing_services]

        print(f"Found {len(existing_services)} existing services:")
        for s in existing_services:
            print(f"  - {s.name} (slug: {s.slug})")

        # Create the service catalog service instance
        service_catalog_service = ServiceCatalogService()

        # Add only services that don't already exist
        created_count = 0
        for service_data in original_services:
            if service_data["slug"] not in existing_slugs:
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
                    service = service_catalog_service.create_service(session, service_create)
                    print(f"✓ Created service: {service.name}")
                    created_count += 1
                except ValueError as e:
                    print(f"⚠ Service creation failed: {service_data['name']} - {e}")
            else:
                print(f"- Service already exists: {service_data['name']}")

        print(f"\nCompleted! Added {created_count} new services.")
        print("The frontend will now display these services with the same UI and images as the original static ones.")
        print("Admins can still manage these services through the admin panel.")


if __name__ == "__main__":
    print("Adding original static services to the database...")
    add_original_services()
    print("Service addition complete!")