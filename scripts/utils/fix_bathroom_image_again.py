#!/usr/bin/env python3
"""
Script to fix the bathroom image to use the correct existing file
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def fix_bathroom_image():
    """Fix the bathroom image to use the correct existing file"""

    print("Fixing bathroom image to use correct existing file...")

    with get_session_context() as session:
        # Find the bathroom service by ID
        bathroom_service = session.get(Service, 29)  # Bathroom Deep Clean service

        if bathroom_service:
            print(f"Found service: {bathroom_service.name} (ID: {bathroom_service.id})")
            print(f"Current image path: {bathroom_service.image_path}")

            # Set to the actual existing file
            bathroom_service.image_path = "/images/services/bathroom-service.webp"
            session.add(bathroom_service)

            session.commit()

            print(f"Updated image path to: {bathroom_service.image_path}")
            print("Bathroom image has been fixed to use the existing file.")
        else:
            print("Could not find Bathroom Deep Clean service in the database")

if __name__ == "__main__":
    fix_bathroom_image()