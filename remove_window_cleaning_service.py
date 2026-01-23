#!/usr/bin/env python3
"""
Script to remove the window cleaning main service and its associated services from the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def remove_window_cleaning_services():
    """Remove the window cleaning main service and its associated services from the database"""
    print("Removing window cleaning services from the database...")

    with get_session_context() as session:
        # First, find the main window cleaning service (ID 20 based on our check)
        main_window_service = session.get(Service, 20)

        if not main_window_service or "window" not in main_window_service.name.lower():
            # Let's find it by name instead
            statement = select(Service).where(
                Service.name.ilike("%window%") & (Service.service_type == "main_service")
            )
            main_window_service = session.exec(statement).first()

        if not main_window_service:
            print("Window cleaning main service not found.")
            return

        print(f"Found main window cleaning service: {main_window_service.name} (ID: {main_window_service.id})")

        # Find all services that have this main service as parent
        child_services = session.exec(
            select(Service).where(Service.parent_service_id == main_window_service.id)
        ).all()

        print(f"Found {len(child_services)} child services to remove:")
        for service in child_services:
            print(f"  - ID: {service.id}, Name: {service.name}, Type: {service.service_type}")

        # Also find any services that might have these child services as parents (grandchildren)
        grandchild_services = []
        for child in child_services:
            grandchildren = session.exec(
                select(Service).where(Service.parent_service_id == child.id)
            ).all()
            grandchild_services.extend(grandchildren)

        if grandchild_services:
            print(f"Found {len(grandchild_services)} grandchild services to remove:")
            for service in grandchild_services:
                print(f"  - ID: {service.id}, Name: {service.name}, Type: {service.service_type}")

        # Collect all services to delete
        all_services_to_delete = [main_window_service] + child_services + grandchild_services

        print(f"\nTotal services to delete: {len(all_services_to_delete)}")

        # Delete all services
        for service in all_services_to_delete:
            print(f"Deleting service: {service.name} (ID: {service.id})")
            session.delete(service)

        # Commit the transaction
        session.commit()

        print(f"\nSuccessfully removed {len(all_services_to_delete)} window cleaning related services from the database.")


if __name__ == "__main__":
    remove_window_cleaning_services()