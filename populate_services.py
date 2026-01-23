#!/usr/bin/env python3
"""
Script to populate the database with the original static services
"""

import sys
import os
import django
from datetime import datetime
import asyncio

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Set up Django settings
os.environ.setdefault('PYTHONPATH', os.path.join(os.path.dirname(__file__), 'backend'))
os.environ.setdefault('DATABASE_URL', 'sqlite:///./test.db')  # This will be overridden by actual DB

# Import backend modules
import asyncio
from backend.src.database import get_session
from backend.src.models.database_models import Service, ServiceCreate
from sqlmodel import Session, select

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

    async with get_session() as session:
        # Check if services already exist
        existing_services = await session.exec(select(Service))
        existing_slugs = [s.slug for s in existing_services.all()]

        for service_data in original_services:
            if service_data["slug"] not in existing_slugs:
                service = Service(
                    slug=service_data["slug"],
                    name=service_data["name"],
                    description=service_data["description"],
                    category=service_data["category"],
                    icon=service_data["icon"],
                    is_active=service_data["is_active"]
                )
                session.add(service)
                print(f"Added service: {service_data['name']}")
            else:
                print(f"Service already exists: {service_data['name']}")

        await session.commit()
        print("All original services have been added to the database!")

if __name__ == "__main__":
    asyncio.run(create_original_services())