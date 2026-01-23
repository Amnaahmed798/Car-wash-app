#!/usr/bin/env python3
"""
Script to check for window cleaning service in the database
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_window_cleaning_service():
    """Check for window cleaning service in the database"""
    print("Checking for window cleaning services in the database...")

    with get_session_context() as session:
        # Find services with 'window' in the name
        statement = select(Service).where(Service.name.ilike("%window%"))
        window_services = session.exec(statement).all()

        if window_services:
            print(f"Found {len(window_services)} window cleaning service(s):")
            for service in window_services:
                print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}, Type: {service.service_type}")
        else:
            print("No window cleaning services found.")

        # Also check for services with 'window' in the slug
        statement = select(Service).where(Service.slug.ilike("%window%"))
        window_slug_services = session.exec(statement).all()

        if window_slug_services and len([s for s in window_slug_services if s.id not in [ws.id for ws in window_services]]) > 0:
            print("\nFound services with 'window' in the slug:")
            for service in window_slug_services:
                if not any(s.id == service.id for s in window_services):
                    print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}, Type: {service.service_type}")

        # Get all main services to see if there's a main "Window Cleaning" service
        main_services = session.exec(select(Service).where(Service.service_type == "main_service")).all()
        print(f"\nFound {len(main_services)} main services:")
        for service in main_services:
            if "window" in service.name.lower():
                print(f"  ID: {service.id}, Name: {service.name}, Slug: {service.slug}, Type: {service.service_type}")


if __name__ == "__main__":
    check_window_cleaning_service()