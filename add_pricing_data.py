#!/usr/bin/env python3
"""
Script to add pricing data for existing services
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from backend.src.database import engine
from sqlmodel import Session, select
from backend.src.models.database_models import Service, Pricing
import json

def add_pricing_data():
    """Add pricing data for existing services"""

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

    with Session(engine) as session:
        # Get all services
        services = session.exec(select(Service)).all()

        print(f"Found {len(services)} services to add pricing for...")

        for service in services:
            # Check if pricing already exists for this service
            existing_pricing = session.exec(
                select(Pricing).where(Pricing.service_id == service.id)
            ).first()

            if existing_pricing:
                print(f"Service '{service.name}' (ID: {service.id}) already has pricing, skipping...")
                continue

            # Get pricing based on service slug, or use default if not found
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
            print(f"Added pricing for service '{service.name}' (ID: {service.id})")

        session.commit()
        print("Pricing data added successfully!")

if __name__ == "__main__":
    print("Adding pricing data to services...")
    add_pricing_data()
    print("Pricing data addition complete!")