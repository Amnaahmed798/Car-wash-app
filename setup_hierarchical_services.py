#!/usr/bin/env python3
"""
Script to set up the proper service hierarchy with main services, head categories, and sub categories
to match the structure expected by the services pages.
"""

import sys
import os
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service, ServiceCreate
from sqlmodel import Session, select

def setup_hierarchical_services():
    """Set up the proper three-tier service hierarchy: Main Service -> Head Categories -> Sub Categories"""

    print("Setting up proper hierarchical services...")

    with get_session_context() as session:
        # Get all existing main services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")
        for service in existing_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Create a mapping of existing services by slug
        services_by_slug = {service.slug: service for service in existing_services}

        # Define the proper hierarchy structure as expected by the services page
        hierarchy_structure = {
            "car-washing": {
                "name": "Car Washing",
                "head_categories": {
                    "interior-services-category": {
                        "name": "Interior Services",
                        "sub_categories": [
                            {
                                "slug": "interior-basic",
                                "name": "Interior Basic Clean",
                                "description": "Basic interior cleaning including vacuuming seats and carpets, wiping down dashboard and surfaces, cleaning windows, and removing surface debris."
                            },
                            {
                                "slug": "interior-vacuum",
                                "name": "Interior Vacuum",
                                "description": "Thorough vacuuming of seats, carpets, floor mats, and hard-to-reach areas using professional-grade equipment."
                            },
                            {
                                "slug": "interior-detail",
                                "name": "Interior Detail",
                                "description": "Comprehensive interior detailing including deep cleaning of seats, carpets, and upholstery, conditioning of leather surfaces."
                            }
                        ]
                    },
                    "exterior-services-category": {
                        "name": "Exterior Services",
                        "sub_categories": [
                            {
                                "slug": "exterior-basic",
                                "name": "Exterior Basic Wash",
                                "description": "Basic exterior wash including soap wash, rinse, and hand dry. Includes cleaning of wheels and tires."
                            },
                            {
                                "slug": "exterior-wax",
                                "name": "Wax & Polish",
                                "description": "Professional waxing and polishing service that protects your car's paint while providing a deep shine."
                            },
                            {
                                "slug": "exterior-detail",
                                "name": "Full Exterior Detail",
                                "description": "Complete exterior detailing including clay bar treatment to remove contaminants, paint correction for swirl marks."
                            }
                        ]
                    }
                }
            },
            "house-cleaning": {
                "name": "House Cleaning",
                "head_categories": {
                    "deep-cleaning-category": {
                        "name": "Deep Cleaning",
                        "sub_categories": [
                            {
                                "slug": "deep-kitchen",
                                "name": "Kitchen Deep Clean",
                                "description": "Comprehensive deep cleaning of kitchen including appliances, cabinets, countertops, sink, and backsplash."
                            },
                            {
                                "slug": "deep-bathroom",
                                "name": "Bathroom Deep Clean",
                                "description": "Thorough cleaning of bathroom including toilet, shower, tub, sink, mirrors, and tile surfaces."
                            },
                            {
                                "slug": "deep-floor",
                                "name": "Floor Cleaning",
                                "description": "Deep cleaning and mopping of all floor surfaces including hardwood, tile, laminate, and other materials."
                            }
                        ]
                    },
                    "home-care-category": {
                        "name": "Home Care",
                        "sub_categories": [
                            {
                                "slug": "maintenance-windows",
                                "name": "Window Cleaning",
                                "description": "Professional cleaning of interior and exterior windows, frames, and sills. Streak-free finish."
                            },
                            {
                                "slug": "maintenance-dusting",
                                "name": "Dusting Service",
                                "description": "Comprehensive dusting of all furniture, electronics, blinds, and surfaces throughout the home."
                            },
                            {
                                "slug": "maintenance-organizing",
                                "name": "Organizing Service",
                                "description": "Professional organizing and tidying of living spaces, closets, and storage areas."
                            }
                        ]
                    }
                }
            },
            "deep-cleaning": {
                "name": "Deep Cleaning",
                "head_categories": {
                    "sanitization-category": {
                        "name": "Sanitization",
                        "sub_categories": [
                            {
                                "slug": "sanitization-basic",
                                "name": "Basic Sanitization",
                                "description": "Basic sanitization service using EPA-approved disinfectants to eliminate germs and bacteria."
                            },
                            {
                                "slug": "sanitization-disinfection",
                                "name": "Disinfection Service",
                                "description": "Advanced disinfection treatment using hospital-grade disinfectants with fogging technology."
                            },
                            {
                                "slug": "sanitization-ozone",
                                "name": "Ozone Treatment",
                                "description": "Ozone-based sanitization that eliminates odors, allergens, and pathogens at the molecular level."
                            }
                        ]
                    },
                    "detailing-category": {
                        "name": "Detailing",
                        "sub_categories": [
                            {
                                "slug": "detailing-scrub",
                                "name": "Scrubbing Service",
                                "description": "Deep scrubbing of surfaces to remove stubborn stains, grime, and buildup."
                            },
                            {
                                "slug": "detailing-polish",
                                "name": "Polishing Service",
                                "description": "Surface polishing and restoration to bring back the original shine and luster."
                            },
                            {
                                "slug": "detailing-steam",
                                "name": "Steam Cleaning",
                                "description": "High-temperature steam cleaning that sanitizes and deep cleans without chemicals."
                            }
                        ]
                    }
                }
            },
            "gardening": {
                "name": "Gardening",
                "head_categories": {
                    "landscaping-category": {
                        "name": "Landscaping",
                        "sub_categories": [
                            {
                                "slug": "landscaping-pruning",
                                "name": "Pruning Service",
                                "description": "Professional plant pruning to promote healthy growth and enhance garden aesthetic appeal."
                            },
                            {
                                "slug": "landscaping-planting",
                                "name": "Planting Service",
                                "description": "Garden planting and installation of flowers, shrubs, and trees."
                            },
                            {
                                "slug": "landscaping-trimming",
                                "name": "Lawn Trimming",
                                "description": "Precision lawn trimming around edges, walkways, and garden beds."
                            }
                        ]
                    },
                    "maintenance-category": {
                        "name": "Maintenance",
                        "sub_categories": [
                            {
                                "slug": "maintenance-mowing",
                                "name": "Lawn Mowing",
                                "description": "Regular lawn mowing service to maintain optimal grass height and promote healthy growth."
                            },
                            {
                                "slug": "maintenance-weeding",
                                "name": "Weeding Service",
                                "description": "Comprehensive weed removal from garden beds, lawns, and walkways."
                            },
                            {
                                "slug": "maintenance-fertilizing",
                                "name": "Fertilizing Service",
                                "description": "Professional fertilization program tailored to your garden's needs."
                            }
                        ]
                    }
                }
            },
            "window-cleaning": {
                "name": "Window Cleaning",
                "head_categories": {
                    "exterior-windows-category": {
                        "name": "Exterior Windows",
                        "sub_categories": [
                            {
                                "slug": "exterior-standard",
                                "name": "Standard Exterior Cleaning",
                                "description": "Standard exterior window cleaning using professional tools and solutions."
                            },
                            {
                                "slug": "exterior-pressure",
                                "name": "Pressure Washing Windows",
                                "description": "Pressure washing for windows to remove stubborn dirt and environmental pollutants."
                            },
                            {
                                "slug": "exterior-stain",
                                "name": "Stain Removal",
                                "description": "Specialized stain removal for water spots, mineral deposits, and other difficult stains."
                            }
                        ]
                    },
                    "interior-windows-category": {
                        "name": "Interior Windows",
                        "sub_categories": [
                            {
                                "slug": "interior-standard",
                                "name": "Interior Standard Cleaning",
                                "description": "Interior window cleaning to remove fingerprints, smudges, and indoor pollutants."
                            },
                            {
                                "slug": "interior-stain",
                                "name": "Interior Stain Treatment",
                                "description": "Interior stain treatment for difficult spots, pet marks, and other indoor stains."
                            },
                            {
                                "slug": "interior-polish",
                                "name": "Glass Polish",
                                "description": "Glass polishing service to remove etching, water spots, and minor imperfections."
                            }
                        ]
                    }
                }
            },
            "waterless-wash": {
                "name": "Waterless Wash",
                "head_categories": {
                    "basic-options-category": {
                        "name": "Basic Options",
                        "sub_categories": [
                            {
                                "slug": "basic-standard",
                                "name": "Standard Waterless Wash",
                                "description": "Standard waterless cleaning using biodegradable formulas that lift dirt and grime."
                            },
                            {
                                "slug": "basic-premium",
                                "name": "Premium Waterless Detail",
                                "description": "Premium waterless detailing with additional care for wheels, trim, and interior surfaces."
                            }
                        ]
                    },
                    "premium-options-category": {
                        "name": "Premium Options",
                        "sub_categories": [
                            {
                                "slug": "premium-deluxe",
                                "name": "Deluxe Protection Package",
                                "description": "Complete protection package with waterless wash, ceramic coating, and interior treatment."
                            }
                        ]
                    }
                }
            }
        }

        # Process each main service
        for main_service_slug, service_data in hierarchy_structure.items():
            if main_service_slug not in services_by_slug:
                print(f"Warning: Main service '{main_service_slug}' not found in database")
                continue

            main_service = services_by_slug[main_service_slug]

            print(f"\nProcessing main service: {main_service.name} (ID: {main_service.id})")

            # Create head categories for this main service
            for head_cat_slug, head_cat_data in service_data["head_categories"].items():
                # Check if head category already exists
                existing_head_cat_result = session.exec(
                    select(Service).where(
                        Service.slug == head_cat_slug,
                        Service.service_type == "head_category"
                    )
                )
                existing_head_cat = existing_head_cat_result.first()

                if existing_head_cat:
                    print(f"  Head category '{head_cat_data['name']}' already exists, updating if needed")
                    # Update if needed
                    existing_head_cat.parent_service_id = main_service.id
                    existing_head_cat.service_type = "head_category"  # Ensure correct type
                    session.add(existing_head_cat)
                else:
                    # Create new head category
                    head_category = Service(
                        slug=head_cat_slug,
                        name=head_cat_data["name"],
                        description=f"{head_cat_data['name']} for {main_service.name}",
                        category=main_service.category,
                        icon="Folder",  # Generic folder icon for categories
                        is_active=True,
                        parent_service_id=main_service.id,
                        service_type="head_category"
                    )
                    session.add(head_category)
                    session.commit()  # Commit to save the head category
                    print(f"  Created head category: {head_cat_data['name']} (ID: {head_category.id})")
                    session.refresh(head_category)  # Refresh to get the ID

                    # Now update sub categories for this head category
                    for sub_cat_data in head_cat_data["sub_categories"]:
                        # Look for existing service with this slug (regardless of type)
                        existing_sub_result = session.exec(
                            select(Service).where(
                                Service.slug == sub_cat_data["slug"]
                            )
                        )
                        existing_sub = existing_sub_result.first()

                        if existing_sub:
                            print(f"    Sub category '{sub_cat_data['name']}' already exists, updating to sub_category type with parent relationship")
                            # Update the existing service to be a sub_category with proper parent
                            existing_sub.parent_service_id = head_category.id
                            existing_sub.service_type = "sub_category"
                            existing_sub.name = sub_cat_data["name"]
                            existing_sub.description = sub_cat_data["description"]
                            existing_sub.category = head_category.name.lower().replace(" ", "-")
                            session.add(existing_sub)
                        else:
                            # Create new sub category (this shouldn't happen in practice since they should already exist)
                            sub_category = Service(
                                slug=sub_cat_data["slug"],
                                name=sub_cat_data["name"],
                                description=sub_cat_data["description"],
                                category=head_category.name.lower().replace(" ", "-"),
                                icon="File",  # Generic file icon for sub categories
                                is_active=True,
                                parent_service_id=head_category.id,
                                service_type="sub_category"
                            )
                            session.add(sub_category)
                            session.commit()  # Commit to save the sub category
                            session.refresh(sub_category)  # Refresh to get the ID
                            print(f"    Created sub category: {sub_cat_data['name']} (ID: {sub_category.id})")

            session.commit()

        print("\nHierarchical services setup complete!")

        # Verify the hierarchy
        print("\nVerifying the created hierarchy:")
        all_services_result = session.exec(select(Service))
        all_services_list = all_services_result.all()

        # Group services by type
        main_services = [s for s in all_services_list if s.service_type == "main_service"]
        head_categories = [s for s in all_services_list if s.service_type == "head_category"]
        sub_categories = [s for s in all_services_list if s.service_type == "sub_category"]
        sub_services = [s for s in all_services_list if s.service_type == "sub_service"]

        print(f"Main Services: {len(main_services)}")
        print(f"Head Categories: {len(head_categories)}")
        print(f"Sub Categories: {len(sub_categories)}")
        print(f"Legacy Sub Services: {len(sub_services)}")

if __name__ == "__main__":
    setup_hierarchical_services()