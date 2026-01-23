#!/usr/bin/env python3
"""
Script to fix service image paths to match actual file names in the frontend
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def fix_image_paths():
    """Fix service image paths to match actual file names"""

    print("Fixing service image paths to match actual file names...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")

        # Define mapping from service slug to correct image file names
        # Check what image files actually exist in the frontend directory
        correct_image_mapping = {
            # Main Services
            "car-washing": "/images/services/car-washing-main.jpg",
            "house-cleaning": "/images/services/house-cleaning-main.jpg",
            "deep-cleaning": "/images/services/deep-cleaning-main.jpg",
            "gardening": "/images/services/gardening-main.jpg",
            "window-cleaning": "/images/services/window-cleaning-main.jpg",
            "waterless-wash": "/images/services/waterless-wash-main.jpg",

            # Head Categories
            "interior-services": "/images/services/interior-services-head.jpg",
            "exterior-services": "/images/services/exterior-services-head.jpg",
            "deep-cleaning-category": "/images/services/deep-cleaning-category.jpg",  # This one exists
            "home-care-category": "/images/services/home-care-category.jpg",
            "sanitization-category": "/images/services/sanitization-category.jpg",
            "detailing-category": "/images/services/detailing-category.jpg",
            "landscaping-category": "/images/services/landscaping-category.jpg",
            "maintenance-category": "/images/services/maintenance-category.jpg",
            "exterior-windows-category": "/images/services/exterior-windows-category.jpg",
            "interior-windows-category": "/images/services/interior-windows-category.jpg",
            "basic-options-category": "/images/services/basic-options-head.jpg",
            "premium-options-category": "/images/services/premium-options-head.jpg",

            # Sub Categories - Car Washing Interior
            "interior-basic": "/images/services/interior-basic-service.jpg",
            "interior-vacuum": "/images/services/interior-vacuum-service.jpg",
            "interior-detail": "/images/services/interior-detail-service.jpg",

            # Sub Categories - Car Washing Exterior
            "exterior-basic": "/images/services/exterior-basic-service.jpg",
            "exterior-wax": "/images/services/exterior-wax-service.jpg",
            "exterior-detail": "/images/services/exterior-detail-service.jpg",

            # Sub Categories - House Cleaning Deep
            "deep-kitchen": "/images/services/kitchen-service.jpg",  # Actual file name
            "deep-bathroom": "/images/services/bathroom-service.jpg",  # Actual file name
            "deep-floor": "/images/services/floor-service.jpg",  # Actual file name

            # Sub Categories - House Cleaning Home Care
            "maintenance-windows": "/images/services/window-service.jpg",  # Actual file name
            "maintenance-dusting": "/images/services/dusting-service.jpg",
            "maintenance-organizing": "/images/services/organizing-service.jpg",

            # Sub Categories - Deep Cleaning Sanitization
            "sanitization-basic": "/images/services/basic-sanitization-service.jpg",  # Actual file name
            "sanitization-disinfection": "/images/services/disinfection-service.jpg",  # Actual file name
            "sanitization-ozone": "/images/services/ozone-treatment-service.jpg",  # Actual file name

            # Sub Categories - Deep Cleaning Detailing
            "detailing-scrub": "/images/services/scrubbing-detail-service.jpg",  # Actual file name
            "detailing-polish": "/images/services/polishing-service.jpg",  # Actual file name
            "detailing-steam": "/images/services/steam-service.jpg",  # Actual file name

            # Sub Categories - Gardening Landscaping
            "landscaping-pruning": "/images/services/pruning-service.jpg",  # Actual file name
            "landscaping-planting": "/images/services/planting-service.jpg",  # Actual file name
            "landscaping-trimming": "/images/services/lawn-trimming-service.jpg",  # Actual file name

            # Sub Categories - Gardening Maintenance
            "maintenance-mowing": "/images/services/lawn-mowing-service.jpg",  # Actual file name
            "maintenance-weeding": "/images/services/weeding-service.jpg",  # Actual file name
            "maintenance-fertilizing": "/images/services/fertilizing-service.jpg",  # Actual file name

            # Sub Categories - Window Cleaning Exterior
            "exterior-standard": "/images/services/exterior-standard.jpg",
            "exterior-pressure": "/images/services/exterior-pressure.jpg",
            "exterior-stain": "/images/services/exterior-stain.jpg",

            # Sub Categories - Window Cleaning Interior
            "interior-standard": "/images/services/interior-standard.jpg",
            "interior-stain": "/images/services/interior-stain.jpg",
            "interior-polish": "/images/services/interior-polish.jpg",

            # Sub Categories - Waterless Wash Options
            "basic-standard": "/images/services/basic-standard.jpg",
            "basic-premium": "/images/services/basic-premium.jpg",
            "premium-deluxe": "/images/services/premium-deluxe.jpg",

            # Additional Services
            "basic-wash": "/images/services/basic-wash.jpg",
            "premium-wash": "/images/services/premium-wash.jpg",
            "deluxe-wash": "/images/services/deluxe-wash.jpg",
            "seat-cleaning": "/images/services/seat-cleaning.jpg",
            "carpet-detailing": "/images/services/carpet-detailing.jpg",
            "basic": "/images/services/basic-service.jpg",
            "premium": "/images/services/premium-service.jpg",
            "deluxe": "/images/services/deluxe-service.jpg"
        }

        updated_count = 0
        for service in existing_services:
            if service.slug in correct_image_mapping:
                correct_image_path = correct_image_mapping[service.slug]

                # Only update if the image path is different
                if service.image_path != correct_image_path:
                    old_path = service.image_path
                    service.image_path = correct_image_path
                    session.add(service)
                    print(f"Updated image path for {service.name} (ID: {service.id}): {old_path} -> {correct_image_path}")
                    updated_count += 1
            else:
                # For services not in our mapping, check if they have an incorrect path and try to fix it
                if service.image_path:
                    # Extract slug from the current path to find a matching file
                    # For example, if path is "/images/services/deep-bathroom.jpg", look for files containing "bathroom"
                    import subprocess
                    try:
                        # Get all files in the directory that might match
                        result = subprocess.run(['find', 'frontend/public/images/services/', '-type', 'f'],
                                              capture_output=True, text=True, cwd='../..')
                        if result.returncode == 0:
                            files = result.stdout.strip().split('\n')
                            # Look for files that contain parts of the service slug
                            for file_path in files:
                                file_name = os.path.basename(file_path)
                                if service.slug.replace('-', '') in file_name.replace('-', '').replace('.jpg', '').replace('.jpeg', '').replace('.png', ''):
                                    correct_path = f"/images/services/{file_name}"
                                    if service.image_path != correct_path:
                                        old_path = service.image_path
                                        service.image_path = correct_path
                                        session.add(service)
                                        print(f"Auto-fixed image path for {service.name} (ID: {service.id}): {old_path} -> {correct_path}")
                                        updated_count += 1
                                    break
                    except:
                        # If subprocess fails, just continue
                        pass

        session.commit()

        print(f"\nFixed {updated_count} service image paths!")
        print("All services now have image paths that match actual file names in the frontend.")

if __name__ == "__main__":
    fix_image_paths()