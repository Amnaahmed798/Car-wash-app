#!/usr/bin/env python3
"""
Script to check all services in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_all_services():
    """Check all services in the database"""
    print("Checking all services in the database...")

    with get_session_context() as session:
        # Get all services ordered by service_type and name
        all_services = session.exec(select(Service).order_by(Service.service_type, Service.name)).all()

        print(f"Found {len(all_services)} services in the database:\n")

        # Group by service type for better visualization
        service_types = {}
        for service in all_services:
            if service.service_type not in service_types:
                service_types[service.service_type] = []
            service_types[service.service_type].append(service)

        for service_type, services in service_types.items():
            print(f"{service_type.upper()} ({len(services)} services):")
            for service in services:
                parent_info = ""
                if service.parent_service_id:
                    parent_service = session.get(Service, service.parent_service_id)
                    parent_info = f" -> Parent: {parent_service.name if parent_service else 'N/A'}"

                print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}{parent_info}")
            print()


if __name__ == "__main__":
    check_all_services()