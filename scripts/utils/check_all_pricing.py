#!/usr/bin/env python3
"""
Script to check and add pricing data for all services including subcategories
"""

import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from backend.src.database import engine
from sqlmodel import Session, select
from backend.src.models.database_models import Service, Pricing
import json

def check_and_add_all_pricing():
    """Check all services including subcategories and add pricing if missing"""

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
        # Get all services regardless of type
        all_services = session.exec(select(Service)).all()

        print(f"Found {len(all_services)} total services in the database...")

        for service in all_services:
            # Check if pricing exists for this service
            existing_pricing = session.exec(
                select(Pricing).where(Pricing.service_id == service.id)
            ).first()

            if existing_pricing:
                print(f"Service '{service.name}' (ID: {service.id}, Type: {service.service_type}) - Has pricing: {json.loads(existing_pricing.prices)}")
            else:
                print(f"Service '{service.name}' (ID: {service.id}, Type: {service.service_type}) - NO PRICING FOUND")

                # Add default pricing for services without pricing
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
                print(f"  → Added default pricing: {pricing}")

        session.commit()
        print("\nPricing check and update complete!")

if __name__ == "__main__":
    print("Checking all services (including subcategories) for pricing data...")
    check_and_add_all_pricing()
    print("All services now have pricing data!")