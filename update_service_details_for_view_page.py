#!/usr/bin/env python3
"""
Script to update service detailed descriptions and image paths for proper view detail page display
"""

import sys
import os
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.src.database import get_session_context
from backend.src.models.database_models import Service
from sqlmodel import Session, select

def update_service_details_for_view_page():
    """Update services with proper detailed descriptions and image paths for view detail page"""

    print("Updating service details for proper view detail page display...")

    with get_session_context() as session:
        # Get all existing services
        all_services_result = session.exec(select(Service))
        existing_services = all_services_result.all()

        print(f"Found {len(existing_services)} services in the database:")
        for service in existing_services:
            print(f"  - ID: {service.id}, Slug: {service.slug}, Name: {service.name}, Type: {service.service_type}")

        # Comprehensive detailed descriptions for each service
        detailed_descriptions = {
            # Main Services
            "car-washing": "Our comprehensive car washing service provides thorough cleaning for both the exterior and interior of your vehicle. Using eco-friendly products and professional-grade equipment, we ensure your car looks its best inside and out. Our service includes exterior washing, interior vacuuming, window cleaning, and surface protection treatments.",
            "house-cleaning": "Professional house cleaning services covering all areas of your home. Our experienced team provides detailed cleaning using safe, effective products. We offer customizable cleaning plans to suit your schedule and specific needs, ensuring your home stays spotless and welcoming.",
            "deep-cleaning": "Intensive deep cleaning services that go beyond surface cleaning to ensure complete sanitization. Our deep cleaning service targets hard-to-reach areas, removes built-up grime, and eliminates allergens and bacteria. Perfect for seasonal cleaning or before/after moving.",
            "gardening": "Complete gardening and landscaping services for maintaining beautiful outdoor spaces. Our skilled gardeners provide planting, pruning, maintenance, and design services. We work with you to create and maintain landscapes that enhance your property's beauty and value.",
            "window-cleaning": "Professional window cleaning services for residential and commercial properties. Using specialized equipment and techniques, we ensure streak-free, crystal-clear results for all types of windows, both interior and exterior. Our service includes frames, sills, and screens.",
            "waterless-wash": "Eco-friendly waterless car wash services that clean without water. Using biodegradable formulas and microfiber towels, we provide convenient cleaning that lifts dirt and grime without scratching your vehicle's surface. Perfect for busy schedules and water conservation.",

            # Head Categories
            "interior-services": "Specialized interior cleaning services for vehicles. Our interior services include comprehensive vacuuming of seats, carpets, and hard-to-reach areas, dashboard and console cleaning, window treatment, and air freshener application. We use appropriate cleaners for different material types.",
            "exterior-services": "Professional exterior car cleaning and detailing services. Our exterior services cover multi-stage washing, tire and wheel cleaning, exterior window washing, and protective treatments. We restore your vehicle's shine and protect its finish.",
            "deep-cleaning-category": "Thorough deep cleaning services for homes. Our deep cleaning category offers intensive cleaning for kitchens, bathrooms, floors, and other areas. We tackle grease, grime, and accumulated dirt that regular cleaning misses, leaving your home fresh and sanitized.",
            "home-care-category": "General home care and maintenance services. Our home care services include window cleaning, dusting, organizing, and routine maintenance. We customize our approach to maintain your preferred level of cleanliness and organization.",
            "sanitization-category": "Professional sanitization and disinfection services. Our sanitization category ensures complete elimination of germs and bacteria from surfaces using EPA-approved products. We follow health guidelines to create safe environments for families and businesses.",
            "detailing-category": "Specialized detailing services for deep cleaning and restoration. Our detailing services include surface scrubbing, polishing, and steam cleaning. We restore surfaces to their original condition using professional techniques and products.",
            "landscaping-category": "Professional landscaping and garden design services. Our landscaping category includes pruning, planting, garden bed preparation, and landscape design. We create beautiful, functional outdoor spaces that complement your property.",
            "maintenance-category": "Regular maintenance services for gardens and outdoor spaces. Our maintenance services include lawn mowing, weeding, fertilizing, and seasonal care. We develop customized maintenance schedules to keep your garden thriving year-round.",
            "exterior-windows-category": "Exterior window cleaning services. Our exterior window services handle high windows, storm windows, and exterior glass surfaces. We use professional tools and safe techniques for hard-to-reach areas.",
            "interior-windows-category": "Interior window cleaning services. Our interior window services ensure streak-free results on all interior glass surfaces. We clean frames, sills, and tracks for complete clarity and hygiene.",
            "basic-options-category": "Basic waterless wash options. Our basic options category offers standard cleaning services using waterless technology. These services provide effective cleaning with minimal environmental impact.",
            "premium-options-category": "Premium waterless wash packages. Our premium options category includes enhanced services with additional treatments like protective coatings and interior detailing.",

            # Sub Categories - Car Washing Interior
            "interior-basic": "Basic interior cleaning includes vacuuming seats and carpets, wiping down dashboard and surfaces, cleaning windows, and removing surface debris. This service refreshes your car's interior with attention to commonly used areas.",
            "interior-vacuum": "Thorough vacuuming of seats, carpets, floor mats, and hard-to-reach areas using professional-grade equipment. We remove dirt, crumbs, and allergens from all interior surfaces, including crevices and cup holders.",
            "interior-detail": "Comprehensive interior detailing includes deep cleaning of seats, carpets, and upholstery, conditioning of leather surfaces, cleaning of door panels, and refreshing of interior plastics. We restore your car's interior to showroom condition.",

            # Sub Categories - Car Washing Exterior
            "exterior-basic": "Basic exterior wash includes soap wash, rinse, and hand dry. We clean wheels and tires, apply tire dressing, and ensure a spot-free finish. This service maintains your car's appearance with regular upkeep.",
            "exterior-wax": "Professional waxing and polishing service that protects your car's paint while providing a deep shine. We apply premium carnauba wax by hand for maximum protection and brilliance, extending the life of your paint job.",
            "exterior-detail": "Complete exterior detailing includes clay bar treatment to remove contaminants, paint correction for swirl marks, wheel and tire cleaning, and multiple protective applications. We restore your car's exterior to pristine condition.",

            # Sub Categories - House Cleaning Deep
            "deep-kitchen": "Comprehensive deep cleaning of kitchen includes degreasing appliances, cleaning inside refrigerator, scrubbing oven and stovetop, sanitizing sink, cleaning cabinet fronts, and mopping floors. We tackle grease and grime that accumulate over time.",
            "deep-bathroom": "Thorough cleaning of bathroom includes scrubbing toilet, shower, and tub, sanitizing sinks and fixtures, cleaning mirrors, mopping floors, and eliminating soap scum and mildew. We ensure hygienic conditions in your bathroom.",
            "deep-floor": "Deep cleaning and mopping of all floor surfaces including hardwood, tile, laminate, and other materials. We move furniture as needed, clean baseboards, and apply appropriate treatments for different flooring types.",

            # Sub Categories - House Cleaning Home Care
            "maintenance-windows": "Professional cleaning of interior and exterior windows, frames, and sills. We use streak-free solutions and proper techniques to achieve crystal-clear results. Our service includes screens when accessible and proper disposal of dirty water.",
            "maintenance-dusting": "Comprehensive dusting of all furniture, electronics, blinds, and surfaces throughout the home. We use microfiber cloths and appropriate cleaners for different materials, working from top to bottom to avoid recontamination.",
            "maintenance-organizing": "Professional organizing and tidying of living spaces, closets, and storage areas. We declutter, arrange items logically, and create systems that maintain organization long-term. Our service helps create calm, functional spaces.",

            # Sub Categories - Deep Cleaning Sanitization
            "sanitization-basic": "Basic sanitization service using EPA-approved disinfectants to eliminate germs and bacteria from high-touch surfaces. We focus on door handles, light switches, phones, remotes, and other frequently contacted areas for improved hygiene.",
            "sanitization-disinfection": "Advanced disinfection treatment using hospital-grade disinfectants with fogging technology. We treat entire rooms systematically, reaching hidden areas and providing long-lasting protection against pathogens.",
            "sanitization-ozone": "Ozone-based sanitization that eliminates odors, allergens, and pathogens at the molecular level. This chemical-free method penetrates fabrics and hard-to-reach spaces for comprehensive sanitization without residue.",

            # Sub Categories - Deep Cleaning Detailing
            "detailing-scrub": "Deep scrubbing of surfaces to remove stubborn stains, grime, and buildup. We use appropriate scrubbing tools and cleaning solutions for different surface types, restoring original appearance without damage.",
            "detailing-polish": "Surface polishing and restoration to bring back the original shine and luster. We use specialized polishes and compounds to remove minor scratches and oxidation, enhancing the appearance of various surfaces.",
            "detailing-steam": "High-temperature steam cleaning that sanitizes and deep cleans without chemicals. Steam penetrates deep into pores and crevices, removing embedded dirt while killing bacteria and allergens safely.",

            # Sub Categories - Gardening Landscaping
            "landscaping-pruning": "Professional plant pruning to promote healthy growth and enhance garden aesthetic appeal. We use proper techniques and timing for different plant types, removing dead or diseased branches while shaping plants attractively.",
            "landscaping-planting": "Garden planting and installation of flowers, shrubs, and trees. We select appropriate plants for your climate and soil conditions, prepare proper planting sites, and provide care instructions for establishment.",
            "landscaping-trimming": "Precision lawn trimming around edges, walkways, and garden beds. We use professional edgers to create clean, defined borders that enhance your landscape's appearance and maintain neatness.",

            # Sub Categories - Gardening Maintenance
            "maintenance-mowing": "Regular lawn mowing service to maintain optimal grass height and promote healthy growth. We adjust cutting height seasonally, bag clippings as requested, and maintain sharp blades for clean cuts.",
            "maintenance-weeding": "Comprehensive weed removal from garden beds, lawns, and walkways. We identify weeds, remove them properly including roots when possible, and recommend prevention strategies for the future.",
            "maintenance-fertilizing": "Professional fertilization program tailored to your garden's needs. We select appropriate fertilizers for different seasons and plant types, applying them at proper rates for healthy growth.",

            # Sub Categories - Window Cleaning Exterior
            "exterior-standard": "Standard exterior window cleaning using professional tools and solutions. We safely reach high windows using proper equipment and techniques, ensuring streak-free results on all exterior glass surfaces.",
            "exterior-pressure": "Pressure washing for windows to remove stubborn dirt and environmental pollutants. We use appropriate pressure levels to clean without damaging window frames or seals, followed by proper rinsing.",
            "exterior-stain": "Specialized stain removal for water spots, mineral deposits, and other difficult stains. We use specific treatments and techniques to address different types of staining without harming glass or frames.",

            # Sub Categories - Window Cleaning Interior
            "interior-standard": "Interior window cleaning to remove fingerprints, smudges, and indoor pollutants. We use lint-free materials and proper solutions to achieve crystal-clear results without streaking.",
            "interior-stain": "Interior stain treatment for difficult spots, pet marks, and other indoor stains. We identify stain types and use appropriate solvents and techniques for effective removal.",
            "interior-polish": "Glass polishing service to remove etching, water spots, and minor imperfections. We use specialized compounds to restore clarity and smoothness to glass surfaces affected by mineral deposits.",

            # Sub Categories - Waterless Wash Options
            "basic-standard": "Standard waterless cleaning using biodegradable formulas that lift dirt and grime without scratching surfaces. We use premium microfiber towels for application and buffing to achieve clean, protected surfaces.",
            "basic-premium": "Premium waterless detailing with additional care for wheels, trim, and interior surfaces. This service includes enhanced cleaning products and additional attention to detail for superior results.",
            "premium-deluxe": "Complete protection package with waterless wash, ceramic coating, and interior treatment. This comprehensive service provides long-lasting protection and premium results for discerning customers.",

            # Additional Services
            "basic-wash": "Our basic wash service includes exterior wash, tire cleaning, and basic interior vacuuming. This service provides essential cleaning for regular maintenance of your vehicle's appearance.",
            "premium-wash": "Premium wash service with added features like wax, interior cleaning, and tire dressing. This service offers enhanced protection and attention to detail beyond the basic wash.",
            "deluxe-wash": "Deluxe wash service with complete detailing including interior and exterior treatment. This comprehensive service provides thorough cleaning and protection for your entire vehicle.",
            "seat-cleaning": "Professional seat cleaning service to remove stains and refresh fabric or leather seating. We use appropriate cleaners for different material types and provide conditioning for leather seats.",
            "carpet-detailing": "Specialized carpet and upholstery detailing to deep clean and restore textile surfaces. We remove embedded dirt, stains, and odors while protecting fabric integrity and appearance.",
            "basic": "Basic service option providing essential cleaning and maintenance. This service offers core benefits at an economical price point for regular maintenance.",
            "premium": "Premium service option with enhanced features and attention to detail. This service includes additional treatments and higher-quality products for superior results.",
            "deluxe": "Deluxe service option with comprehensive treatment and additional benefits. This service provides the highest level of care with extended coverage and premium products."
        }

        # Proper image paths for services
        service_images = {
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
            "deep-cleaning-category": "/images/services/deep-cleaning-head.jpg",
            "home-care-category": "/images/services/home-care-head.jpg",
            "sanitization-category": "/images/services/sanitization-head.jpg",
            "detailing-category": "/images/services/detailing-head.jpg",
            "landscaping-category": "/images/services/landscaping-head.jpg",
            "maintenance-category": "/images/services/maintenance-head.jpg",
            "exterior-windows-category": "/images/services/exterior-windows-head.jpg",
            "interior-windows-category": "/images/services/interior-windows-head.jpg",
            "basic-options-category": "/images/services/basic-options-head.jpg",
            "premium-options-category": "/images/services/premium-options-head.jpg",

            # Sub Categories - Car Washing Interior
            "interior-basic": "/images/services/interior-basic.jpg",
            "interior-vacuum": "/images/services/interior-vacuum.jpg",
            "interior-detail": "/images/services/interior-detail.jpg",

            # Sub Categories - Car Washing Exterior
            "exterior-basic": "/images/services/exterior-basic.jpg",
            "exterior-wax": "/images/services/exterior-wax.jpg",
            "exterior-detail": "/images/services/exterior-detail.jpg",

            # Sub Categories - House Cleaning Deep
            "deep-kitchen": "/images/services/deep-kitchen.jpg",
            "deep-bathroom": "/images/services/deep-bathroom.jpg",
            "deep-floor": "/images/services/deep-floor.jpg",

            # Sub Categories - House Cleaning Home Care
            "maintenance-windows": "/images/services/maintenance-windows.jpg",
            "maintenance-dusting": "/images/services/maintenance-dusting.jpg",
            "maintenance-organizing": "/images/services/maintenance-organizing.jpg",

            # Sub Categories - Deep Cleaning Sanitization
            "sanitization-basic": "/images/services/sanitization-basic.jpg",
            "sanitization-disinfection": "/images/services/sanitization-disinfection.jpg",
            "sanitization-ozone": "/images/services/sanitization-ozone.jpg",

            # Sub Categories - Deep Cleaning Detailing
            "detailing-scrub": "/images/services/detailing-scrub.jpg",
            "detailing-polish": "/images/services/detailing-polish.jpg",
            "detailing-steam": "/images/services/detailing-steam.jpg",

            # Sub Categories - Gardening Landscaping
            "landscaping-pruning": "/images/services/landscaping-pruning.jpg",
            "landscaping-planting": "/images/services/landscaping-planting.jpg",
            "landscaping-trimming": "/images/services/landscaping-trimming.jpg",

            # Sub Categories - Gardening Maintenance
            "maintenance-mowing": "/images/services/maintenance-mowing.jpg",
            "maintenance-weeding": "/images/services/maintenance-weeding.jpg",
            "maintenance-fertilizing": "/images/services/maintenance-fertilizing.jpg",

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

        # Update services with proper detailed descriptions and images
        updated_count = 0
        for service in existing_services:
            updated = False

            # Set detailed description
            if service.slug in detailed_descriptions:
                service.detailed_description = detailed_descriptions[service.slug]
                print(f"Updated detailed description for: {service.name} (ID: {service.id})")
                updated = True
            else:
                # Set a default detailed description if not in our mapping
                service.detailed_description = f"Professional {service.name.lower()} service. This comprehensive service provides high-quality {service.name.lower()} with attention to detail and customer satisfaction. Our experienced professionals use industry-leading techniques and products to deliver exceptional results."
                print(f"Set default detailed description for: {service.name} (ID: {service.id})")
                updated = True

            # Set image path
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

        print(f"\nUpdated {updated_count} services with proper detailed descriptions and images!")
        print("All services now have comprehensive descriptions and proper image paths for the view detail page.")

if __name__ == "__main__":
    update_service_details_for_view_page()