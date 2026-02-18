#!/usr/bin/env python3
"""
Script to fix the service pricing data linkage
"""

import asyncio
from sqlmodel import Session, SQLModel, create_engine, select
from sqlalchemy import text
from src.models.database_models import Service, Pricing
from src.database import engine
import json

def fix_pricing_linkage():
    """Fix the pricing linkage to ensure all services have corresponding pricing"""
    with Session(engine) as session:
        # Get all services that should have pricing (sub-services)
        services = session.exec(
            select(Service)
            .where(Service.service_type.in_(["sub_category", "sub_service"]))
        ).all()

        print(f"Found {len(services)} services that should have pricing")

        # Get existing pricing records
        existing_pricing = session.exec(select(Pricing)).all()
        existing_service_ids = {p.service_id for p in existing_pricing}

        print(f"Found {len(existing_pricing)} existing pricing records")

        # Default pricing template
        default_prices = {"sedan": 50.00, "suv": 65.00, "hatchback": 45.00, "bike": 30.00}

        created_count = 0

        for service in services:
            if service.id not in existing_service_ids:
                # Create pricing for this service
                pricing = Pricing(
                    service_id=service.id,
                    prices=json.dumps(default_prices)
                )
                session.add(pricing)
                print(f"Created pricing for service: {service.name} (ID: {service.id})")
                created_count += 1

        session.commit()
        print(f"\nCreated {created_count} new pricing records")
        print("Pricing linkage fixed successfully!")

if __name__ == "__main__":
    print("Fixing service pricing linkage...")
    fix_pricing_linkage()
    print("Service pricing linkage fix complete!")