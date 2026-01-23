#!/usr/bin/env python3
"""
Script to check all sub_service type services in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_sub_services():
    """Check all sub_service type services in the database"""
    print("Checking all sub_service type services in the database...")

    with get_session_context() as session:
        # Get all services with sub_service type
        sub_services = session.exec(
            select(Service).where(Service.service_type == "sub_service")
        ).all()

        print(f"Found {len(sub_services)} sub_service type services in the database:\n")

        for service in sub_services:
            parent_info = ""
            if service.parent_service_id:
                parent_service = session.get(Service, service.parent_service_id)
                parent_info = f" -> Parent: {parent_service.name if parent_service else 'N/A (ID: ' + str(service.parent_service_id) + ')'}"
            else:
                parent_info = " -> No parent (orphaned)"

            print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}{parent_info}")

        print(f"\nThese {len(sub_services)} services have service_type 'sub_service' and are not part of the main hierarchy.")


if __name__ == "__main__":
    check_sub_services()