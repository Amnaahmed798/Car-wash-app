#!/usr/bin/env python3
"""
Script to change the bathroom image to use JPG format instead of WebP
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def change_bathroom_to_jpg():
    """Change the bathroom image to use JPG format instead of WebP"""

    print("Changing bathroom image to use JPG format...")

    with get_session_context() as session:
        # Find the bathroom service by ID
        bathroom_service = session.get(Service, 29)  # Bathroom Deep Clean service

        if bathroom_service:
            print(f"Found service: {bathroom_service.name} (ID: {bathroom_service.id})")
            print(f"Current image path: {bathroom_service.image_path}")

            # Change to the JPG version
            bathroom_service.image_path = "/images/services/bathroom-service.jpg"
            session.add(bathroom_service)

            session.commit()

            print(f"Updated image path to: {bathroom_service.image_path}")
            print("Bathroom image has been changed to use JPG format.")
        else:
            print("Could not find Bathroom Deep Clean service in the database")

if __name__ == "__main__":
    change_bathroom_to_jpg()