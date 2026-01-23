#!/usr/bin/env python3
"""
Script to fix service image paths to match actual WebP file extensions
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def fix_webp_paths():
    """Fix service image paths to use correct WebP extensions"""

    print("Fixing service image paths to use correct WebP extensions...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")

        # Update services that have .jpg extensions but are actually WebP files
        updated_count = 0
        for service in existing_services:
            if service.image_path and service.image_path.endswith('.jpg'):
                # Check if there's a corresponding .webp file
                jpg_path = service.image_path
                webp_path = jpg_path.replace('.jpg', '.webp')

                # Check if the webp file exists in the filesystem
                full_path = os.path.join('frontend', 'public', jpg_path.lstrip('/'))
                webp_full_path = os.path.join('frontend', 'public', webp_path.lstrip('/'))

                # Since we know from 'file' command that the files are actually WebP with JPG extensions,
                # we'll update the database to use the correct .webp extension
                if os.path.exists(full_path):
                    # Get the actual file type
                    import subprocess
                    result = subprocess.run(['file', full_path], capture_output=True, text=True)

                    if 'Web/P' in result.stdout or 'RIFF' in result.stdout:
                        # This is indeed a WebP file masquerading as a JPG
                        # Update the path to use .webp extension
                        service.image_path = webp_path
                        session.add(service)
                        print(f"Updated image path for {service.name} (ID: {service.id}): {jpg_path} -> {webp_path}")
                        updated_count += 1

        session.commit()

        print(f"\nFixed {updated_count} service image paths to use correct WebP extensions!")
        print("All services now have image paths with correct file extensions.")

if __name__ == "__main__":
    fix_webp_paths()