#!/usr/bin/env python3
"""
Script to add default pricing for existing services
"""

import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, select, create_engine
from backend.src.models.database_models import Service, Pricing
import json

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./car_wash.db")
engine = create_engine(DATABASE_URL)

def add_default_pricing():
    """Add default pricing for all existing services"""

    with Session(engine) as session:
        # Get all services
        all_services = session.exec(select(Service)).all()

        print(f"Found {len(all_services)} services to add pricing for...")

        for service in all_services:
            # Check if pricing already exists for this service
            existing_pricing = session.exec(
                select(Pricing).where(Pricing.service_id == service.id)
            ).first()

            if existing_pricing:
                print(f"Skipping {service.name} - pricing already exists")
                continue

            # Create default pricing based on service name
            if 'car' in service.name.lower() or 'wash' in service.name.lower():
                # Car-related services
                price_set = {
                    'sedan': 50.00,
                    'suv': 65.00,
                    'hatchback': 45.00,
                    'bike': 30.00
                }
            elif 'clean' in service.name.lower() or 'deep' in service.name.lower():
                # Cleaning services
                price_set = {
                    'sedan': 80.00,
                    'suv': 100.00,
                    'hatchback': 70.00,
                    'bike': 40.00
                }
            elif 'garden' in service.name.lower() or 'landscap' in service.name.lower():
                # Gardening services
                price_set = {
                    'sedan': 120.00,
                    'suv': 150.00,
                    'hatchback': 100.00,
                    'bike': 70.00
                }
            elif 'window' in service.name.lower():
                # Window cleaning services
                price_set = {
                    'sedan': 40.00,
                    'suv': 50.00,
                    'hatchback': 35.00,
                    'bike': 25.00
                }
            else:
                # General services
                price_set = {
                    'sedan': 55.00,
                    'suv': 70.00,
                    'hatchback': 50.00,
                    'bike': 35.00
                }

            # Create pricing record
            pricing = Pricing(
                service_id=service.id,
                prices=json.dumps(price_set)
            )

            session.add(pricing)
            print(f"Added pricing for: {service.name} (ID: {service.id})")

        session.commit()
        print("Default pricing added successfully!")

if __name__ == "__main__":
    print("Adding default pricing for services...")
    add_default_pricing()
    print("Pricing setup complete!")