#!/usr/bin/env python3
"""
Script to check the parent of the remaining window cleaning service
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import select


def check_remaining_window_service():
    """Check the parent of the remaining window cleaning service"""
    print("Checking the parent of the remaining window cleaning service...")

    with get_session_context() as session:
        # Find the remaining window cleaning service
        statement = select(Service).where(Service.name.ilike("%window%"))
        window_services = session.exec(statement).all()

        for service in window_services:
            parent_service = None
            if service.parent_service_id:
                parent_service = session.get(Service, service.parent_service_id)

            print(f"Service ID: {service.id}, Name: {service.name}, Type: {service.service_type}")
            if parent_service:
                print(f"  Parent: ID {parent_service.id}, Name: {parent_service.name}")
            else:
                print(f"  No parent (this is a main service)")
            print()


if __name__ == "__main__":
    check_remaining_window_service()