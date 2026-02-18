#!/usr/bin/env python3
"""
Script to remove all sub_service type services from the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service, Pricing
from sqlmodel import select


def remove_sub_services():
    """Remove all sub_service type services from the database"""
    print("Removing all sub_service type services from the database...")

    with get_session_context() as session:
        # Get all services with sub_service type
        sub_services = session.exec(
            select(Service).where(Service.service_type == "sub_service")
        ).all()

        print(f"Found {len(sub_services)} sub_service type services to remove:\n")

        for service in sub_services:
            print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}")

        # Check if any of these services have pricing records that need to be removed first
        service_ids = [service.id for service in sub_services]

        pricing_records = session.exec(
            select(Pricing).where(Pricing.service_id.in_(service_ids))
        ).all()

        if pricing_records:
            print(f"\nFound {len(pricing_records)} pricing records associated with these services. Removing them first...")
            for pricing in pricing_records:
                print(f"  Removing pricing record ID: {pricing.id} for service ID: {pricing.service_id}")
                session.delete(pricing)

        # Now remove the services
        for service in sub_services:
            print(f"\nRemoving service: {service.name} (ID: {service.id})")
            session.delete(service)

        # Commit the transaction
        session.commit()

        print(f"\nSuccessfully removed {len(sub_services)} sub_service type services and {len(pricing_records)} associated pricing records from the database.")


if __name__ == "__main__":
    remove_sub_services()