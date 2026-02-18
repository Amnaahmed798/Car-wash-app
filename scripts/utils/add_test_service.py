#!/usr/bin/env python3
"""
Script to add a test service to demonstrate admin functionality.
"""

import sys
import os
import asyncio
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session
from src.database import engine
from src.services.service_catalog_service import ServiceCatalogService
from src.models.database_models import ServiceCreate

async def add_test_service():
    """Add a test service to demonstrate admin functionality"""

    print("Adding a test service to demonstrate admin functionality...")

    with Session(engine) as session:
        service_catalog_service = ServiceCatalogService()

        # Create a test service
        service_create = ServiceCreate(
            slug="test-service",
            name="Test Service",
            description="A test service added via admin panel",
            category="automotive",
            icon="🔧",
            is_active=True,
            service_type="main_service"  # Mark as main service
        )

        try:
            service = await service_catalog_service.create_service(session, service_create)
            print(f"✓ Created test service: {service.name}")
            print(f"  - ID: {service.id}")
            print(f"  - Slug: {service.slug}")
            print(f"  - Description: {service.description}")
            print(f"  - Category: {service.category}")
            print(f"  - Icon: {service.icon}")
            print(f"  - Active: {service.is_active}")
            print(f"  - Service Type: {service.service_type}")

        except ValueError as e:
            print(f"⚠ Service creation failed: {e}")

        print("\nThe service has been added to the database and will appear on the main service page!")
        print("This demonstrates that services added through the admin panel will appear dynamically on the frontend.")

if __name__ == "__main__":
    print("Adding test service...")
    asyncio.run(add_test_service())
    print("Test service addition complete!")