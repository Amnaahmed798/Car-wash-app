#!/usr/bin/env python3
"""
Script to revert only the bathroom image changes to its original state
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def revert_bathroom_image():
    """Revert only the bathroom image changes to original state"""

    print("Reverting bathroom image changes to original state...")

    with get_session_context() as session:
        # Find the bathroom service by ID
        bathroom_service = session.get(Service, 29)  # Assuming ID 29 is Bathroom Deep Clean

        if bathroom_service:
            print(f"Found service: {bathroom_service.name} (ID: {bathroom_service.id})")
            print(f"Current image path: {bathroom_service.image_path}")

            # Revert to a generic or default image path
            bathroom_service.image_path = "/images/services/default-bathroom.jpg"
            session.add(bathroom_service)

            session.commit()

            print(f"Reverted image path to: {bathroom_service.image_path}")
            print("Bathroom image changes have been reverted.")
        else:
            # Try to find by name if ID doesn't work
            bathroom_result = session.exec(select(Service).where(Service.name == "Bathroom Deep Clean"))
            bathroom_service = bathroom_result.first()

            if bathroom_service:
                print(f"Found service: {bathroom_service.name} (ID: {bathroom_service.id})")
                print(f"Current image path: {bathroom_service.image_path}")

                # Revert to a generic or default image path
                bathroom_service.image_path = "/images/services/default-bathroom.jpg"
                session.add(bathroom_service)

                session.commit()

                print(f"Reverted image path to: {bathroom_service.image_path}")
                print("Bathroom image changes have been reverted.")
            else:
                print("Could not find Bathroom Deep Clean service in the database")

if __name__ == "__main__":
    revert_bathroom_image()