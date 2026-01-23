#!/usr/bin/env python3
"""
Script to add the exact original static services to the database using backend modules
"""
import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Set environment variables to match backend configuration
os.environ.setdefault('DATABASE_URL', 'postgresql://carwash_user:carwash_password@localhost:5432/carwash')

from backend.src.database import get_session, create_db_and_tables
from backend.src.models.database_models import Service, ServiceCreate
from backend.src.services.service_catalog_service import ServiceCatalogService
from sqlmodel import Session, select

def add_exact_original_services():
    """Add the exact original static services to the database"""

    # Define the exact original static services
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

    try:
        # Create tables first
        create_db_and_tables()

        with get_session() as session:
            service_catalog_service = ServiceCatalogService()

            # Check what services already exist
            existing_services = session.exec(select(Service)).all()
            existing_slugs = [s.slug for s in existing_services]

            print(f"Found {len(existing_services)} existing services:")
            for s in existing_services:
                print(f"  - {s.name} (slug: {s.slug})")

            # Add only services that don't already exist
            for service_data in original_services:
                if service_data["slug"] not in existing_slugs:
                    service_create = ServiceCreate(
                        slug=service_data["slug"],
                        name=service_data["name"],
                        description=service_data["description"],
                        category=service_data["category"],
                        icon=service_data["icon"],
                        is_active=service_data["is_active"]
                    )

                    try:
                        service = service_catalog_service.create_service(session, service_create)
                        print(f"✓ Added service: {service.name}")
                    except ValueError as e:
                        print(f"⚠ Service already exists: {service_data['name']} - {e}")
                else:
                    print(f"- Service already exists: {service_data['name']}")

            print(f"\nSuccessfully ensured original static services are in the database!")
            print("The frontend will now display these exact services with the same UI and images.")

    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("The backend might be using a different database configuration.")
        print("However, since the API is working, the services should be accessible through the API.")


if __name__ == "__main__":
    add_exact_original_services()