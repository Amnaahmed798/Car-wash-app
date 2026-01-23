#!/usr/bin/env python3
"""
Script to ensure all services have proper detailed descriptions and image paths for view detail page
"""

import sys
import os
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def setup_detailed_descriptions_and_images():
    """Set up proper detailed descriptions and image paths for all services"""

    print("Setting up detailed descriptions and images for view detail page...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")
        for service in existing_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Define detailed descriptions for each service type
        service_descriptions = {
            # Main Services
            "car-washing": "Comprehensive car washing services including exterior wash, interior cleaning, and detailing. Our car washing service provides thorough cleaning for both the exterior and interior of your vehicle.",
            "house-cleaning": "Professional house cleaning services covering all areas of your home. From basic cleaning to deep cleaning, our house cleaning service ensures your home stays spotless.",
            "deep-cleaning": "Intensive deep cleaning services for thorough sanitation and hygiene. Our deep cleaning service goes beyond surface cleaning to ensure complete sanitization.",
            "gardening": "Complete gardening and landscaping services for maintaining beautiful outdoor spaces. Our gardening service covers everything from basic maintenance to landscape design.",
            "window-cleaning": "Professional window cleaning services for residential and commercial properties. Our window cleaning service ensures streak-free, crystal-clear windows inside and out.",
            "waterless-wash": "Eco-friendly waterless car wash services that clean without water. Our waterless wash service provides convenient cleaning without the need for water or hoses.",

            # Head Categories
            "interior-services": "Specialized interior cleaning services for vehicles. Our interior services include vacuuming, detailing, and sanitization of all interior surfaces.",
            "exterior-services": "Professional exterior car cleaning and detailing services. Our exterior services cover wash, wax, polish, and protection of your vehicle's exterior.",
            "deep-cleaning-category": "Thorough deep cleaning services for homes. Our deep cleaning category offers intensive cleaning for kitchens, bathrooms, floors, and other areas.",
            "home-care-category": "General home care and maintenance services. Our home care services include window cleaning, dusting, organizing, and routine maintenance.",
            "sanitization-category": "Professional sanitization and disinfection services. Our sanitization category ensures complete elimination of germs and bacteria from surfaces.",
            "detailing-category": "Specialized detailing services for deep cleaning and restoration. Our detailing services include scrubbing, polishing, and steam cleaning.",
            "landscaping-category": "Professional landscaping and garden design services. Our landscaping category includes pruning, planting, and garden bed preparation.",
            "maintenance-category": "Regular maintenance services for gardens and outdoor spaces. Our maintenance services include mowing, weeding, and fertilizing.",
            "exterior-windows-category": "Exterior window cleaning services. Our exterior window services handle high windows, storm windows, and exterior glass surfaces.",
            "interior-windows-category": "Interior window cleaning services. Our interior window services ensure streak-free results on all interior glass surfaces.",
            "basic-options-category": "Basic waterless wash options. Our basic options category offers standard cleaning services using waterless technology.",
            "premium-options-category": "Premium waterless wash packages. Our premium options category includes enhanced services with additional treatments.",

            # Sub Categories
            "interior-basic": "Basic interior cleaning including vacuuming seats and carpets, wiping down dashboard and surfaces, cleaning windows, and removing surface debris.",
            "interior-vacuum": "Thorough vacuuming of seats, carpets, floor mats, and hard-to-reach areas using professional-grade equipment.",
            "interior-detail": "Comprehensive interior detailing including deep cleaning of seats, carpets, and upholstery, conditioning of leather surfaces.",
            "exterior-basic": "Basic exterior wash including soap wash, rinse, and hand dry. Includes cleaning of wheels and tires.",
            "exterior-wax": "Professional waxing and polishing service that protects your car's paint while providing a deep shine.",
            "exterior-detail": "Complete exterior detailing including clay bar treatment to remove contaminants, paint correction for swirl marks.",
            "deep-kitchen": "Comprehensive deep cleaning of kitchen including appliances, cabinets, countertops, sink, and backsplash.",
            "deep-bathroom": "Thorough cleaning of bathroom including toilet, shower, tub, sink, mirrors, and tile surfaces.",
            "deep-floor": "Deep cleaning and mopping of all floor surfaces including hardwood, tile, laminate, and other materials.",
            "maintenance-windows": "Professional cleaning of interior and exterior windows, frames, and sills. Streak-free finish.",
            "maintenance-dusting": "Comprehensive dusting of all furniture, electronics, blinds, and surfaces throughout the home.",
            "maintenance-organizing": "Professional organizing and tidying of living spaces, closets, and storage areas.",
            "sanitization-basic": "Basic sanitization service using EPA-approved disinfectants to eliminate germs and bacteria.",
            "sanitization-disinfection": "Advanced disinfection treatment using hospital-grade disinfectants with fogging technology.",
            "sanitization-ozone": "Ozone-based sanitization that eliminates odors, allergens, and pathogens at the molecular level.",
            "detailing-scrub": "Deep scrubbing of surfaces to remove stubborn stains, grime, and buildup.",
            "detailing-polish": "Surface polishing and restoration to bring back the original shine and luster.",
            "detailing-steam": "High-temperature steam cleaning that sanitizes and deep cleans without chemicals.",
            "landscaping-pruning": "Professional plant pruning to promote healthy growth and enhance garden aesthetic appeal.",
            "landscaping-planting": "Garden planting and installation of flowers, shrubs, and trees.",
            "landscaping-trimming": "Precision lawn trimming around edges, walkways, and garden beds.",
            "maintenance-mowing": "Regular lawn mowing service to maintain optimal grass height and promote healthy growth.",
            "maintenance-weeding": "Comprehensive weed removal from garden beds, lawns, and walkways.",
            "maintenance-fertilizing": "Professional fertilization program tailored to your garden's needs.",
            "exterior-standard": "Standard exterior window cleaning using professional tools and solutions.",
            "exterior-pressure": "Pressure washing for windows to remove stubborn dirt and environmental pollutants.",
            "exterior-stain": "Specialized stain removal for water spots, mineral deposits, and other difficult stains.",
            "interior-standard": "Interior window cleaning to remove fingerprints, smudges, and indoor pollutants.",
            "interior-stain": "Interior stain treatment for difficult spots, pet marks, and other indoor stains.",
            "interior-polish": "Glass polishing service to remove etching, water spots, and minor imperfections.",
            "basic-standard": "Standard waterless cleaning using biodegradable formulas that lift dirt and grime.",
            "basic-premium": "Premium waterless detailing with additional care for wheels, trim, and interior surfaces.",
            "premium-deluxe": "Complete protection package with waterless wash, ceramic coating, and interior treatment.",

            # Additional Services
            "basic-wash": "Our basic wash service includes exterior wash, tire cleaning, and basic interior vacuuming.",
            "premium-wash": "Premium wash service with added features like wax, interior cleaning, and tire dressing.",
            "deluxe-wash": "Deluxe wash service with complete detailing including interior and exterior treatment.",
            "seat-cleaning": "Professional seat cleaning service to remove stains and refresh fabric or leather seating.",
            "carpet-detailing": "Specialized carpet and upholstery detailing to deep clean and restore textile surfaces.",
            "basic": "Basic service option providing essential cleaning and maintenance.",
            "premium": "Premium service option with enhanced features and attention to detail.",
            "deluxe": "Deluxe service option with comprehensive treatment and additional benefits."
        }

        # Define image paths for services (these are example paths - adjust as needed)
        service_images = {
            # Main Services
            "car-washing": "/images/services/car-washing.jpg",
            "house-cleaning": "/images/services/house-cleaning.jpg",
            "deep-cleaning": "/images/services/deep-cleaning.jpg",
            "gardening": "/images/services/gardening.jpg",
            "window-cleaning": "/images/services/window-cleaning.jpg",
            "waterless-wash": "/images/services/waterless-wash.jpg",

            # Head Categories
            "interior-services": "/images/services/interior-services.jpg",
            "exterior-services": "/images/services/exterior-services.jpg",
            "deep-cleaning-category": "/images/services/deep-cleaning-category.jpg",
            "home-care-category": "/images/services/home-care-category.jpg",
            "sanitization-category": "/images/services/sanitization-category.jpg",
            "detailing-category": "/images/services/detailing-category.jpg",
            "landscaping-category": "/images/services/landscaping-category.jpg",
            "maintenance-category": "/images/services/maintenance-category.jpg",
            "exterior-windows-category": "/images/services/exterior-windows-category.jpg",
            "interior-windows-category": "/images/services/interior-windows-category.jpg",
            "basic-options-category": "/images/services/basic-options-category.jpg",
            "premium-options-category": "/images/services/premium-options-category.jpg",

            # Sub Categories
            "interior-basic": "/images/services/interior-basic.jpg",
            "interior-vacuum": "/images/services/interior-vacuum.jpg",
            "interior-detail": "/images/services/interior-detail.jpg",
            "exterior-basic": "/images/services/exterior-basic.jpg",
            "exterior-wax": "/images/services/exterior-wax.jpg",
            "exterior-detail": "/images/services/exterior-detail.jpg",
            "deep-kitchen": "/images/services/deep-kitchen.jpg",
            "deep-bathroom": "/images/services/deep-bathroom.jpg",
            "deep-floor": "/images/services/deep-floor.jpg",
            "maintenance-windows": "/images/services/maintenance-windows.jpg",
            "maintenance-dusting": "/images/services/maintenance-dusting.jpg",
            "maintenance-organizing": "/images/services/maintenance-organizing.jpg",
            "sanitization-basic": "/images/services/sanitization-basic.jpg",
            "sanitization-disinfection": "/images/services/sanitization-disinfection.jpg",
            "sanitization-ozone": "/images/services/sanitization-ozone.jpg",
            "detailing-scrub": "/images/services/detailing-scrub.jpg",
            "detailing-polish": "/images/services/detailing-polish.jpg",
            "detailing-steam": "/images/services/detailing-steam.jpg",
            "landscaping-pruning": "/images/services/landscaping-pruning.jpg",
            "landscaping-planting": "/images/services/landscaping-planting.jpg",
            "landscaping-trimming": "/images/services/landscaping-trimming.jpg",
            "maintenance-mowing": "/images/services/maintenance-mowing.jpg",
            "maintenance-weeding": "/images/services/maintenance-weeding.jpg",
            "maintenance-fertilizing": "/images/services/maintenance-fertilizing.jpg",
            "exterior-standard": "/images/services/exterior-standard.jpg",
            "exterior-pressure": "/images/services/exterior-pressure.jpg",
            "exterior-stain": "/images/services/exterior-stain.jpg",
            "interior-standard": "/images/services/interior-standard.jpg",
            "interior-stain": "/images/services/interior-stain.jpg",
            "interior-polish": "/images/services/interior-polish.jpg",
            "basic-standard": "/images/services/basic-standard.jpg",
            "basic-premium": "/images/services/basic-premium.jpg",
            "premium-deluxe": "/images/services/premium-deluxe.jpg",

            # Additional Services
            "basic-wash": "/images/services/basic-wash.jpg",
            "premium-wash": "/images/services/premium-wash.jpg",
            "deluxe-wash": "/images/services/deluxe-wash.jpg",
            "seat-cleaning": "/images/services/seat-cleaning.jpg",
            "carpet-detailing": "/images/services/carpet-detailing.jpg",
            "basic": "/images/services/basic.jpg",
            "premium": "/images/services/premium.jpg",
            "deluxe": "/images/services/deluxe.jpg"
        }

        # Update services with detailed descriptions and images
        updated_count = 0
        for service in existing_services:
            updated = False

            # Set detailed description if not already set or if it's too short
            if not service.detailed_description or len(service.detailed_description.strip()) < 20:
                if service.slug in service_descriptions:
                    service.detailed_description = service_descriptions[service.slug]
                    print(f"Updated detailed description for: {service.name} (ID: {service.id})")
                    updated = True
                else:
                    # Set a default detailed description
                    service.detailed_description = f"This is a comprehensive {service.name.lower()} service. We provide professional {service.name.lower()} with attention to detail and quality results."
                    print(f"Set default detailed description for: {service.name} (ID: {service.id})")
                    updated = True

            # Set image path if not already set
            if not service.image_path:
                if service.slug in service_images:
                    service.image_path = service_images[service.slug]
                    print(f"Set image path for: {service.name} (ID: {service.id})")
                    updated = True
                else:
                    # Set a default image path
                    service.image_path = f"/images/services/{service.slug.replace('-', '_')}.jpg"
                    print(f"Set default image path for: {service.name} (ID: {service.id})")
                    updated = True

            if updated:
                session.add(service)
                updated_count += 1

        session.commit()

        print(f"\nUpdated {updated_count} services with detailed descriptions and images!")
        print("All services now have proper detailed descriptions and image paths for the view detail page.")

if __name__ == "__main__":
    setup_detailed_descriptions_and_images()