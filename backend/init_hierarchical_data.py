#!/usr/bin/env python3
"""
Script to initialize the database with hierarchical services and pricing data for the car wash app.
This creates the proper service hierarchy that the frontend expects.
"""

import asyncio
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy import text
from src.models.database_models import Service, Pricing
from src.database import engine
import json

def create_hierarchical_data():
    """Create hierarchical services and pricing data that matches frontend expectations"""
    with Session(engine) as session:
        # Create main services (top level)
        main_services_data = [
            {
                "name": "Car Washing",
                "slug": "car-washing",
                "description": "Professional car washing and detailing services",
                "category": "automotive",
                "icon": "🚗",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            },
            {
                "name": "House Cleaning",
                "slug": "house-cleaning",
                "description": "Regular house cleaning and maintenance",
                "category": "home",
                "icon": "🏠",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            },
            {
                "name": "Deep Cleaning",
                "slug": "deep-cleaning",
                "description": "Thorough deep cleaning for homes and offices",
                "category": "home",
                "icon": "🧹",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            },
            {
                "name": "Gardening",
                "slug": "gardening",
                "description": "Lawn care and garden maintenance services",
                "category": "outdoor",
                "icon": "🌱",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            },
            {
                "name": "Window Cleaning",
                "slug": "window-cleaning",
                "description": "Professional window and glass cleaning",
                "category": "home",
                "icon": "🪟",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            },
            {
                "name": "Waterless Wash",
                "slug": "waterless-wash",
                "description": "Eco-friendly cleaning without water",
                "category": "automotive",
                "icon": "💧",
                "is_active": True,
                "parent_service_id": None,
                "service_type": "main"
            }
        ]

        main_services = []
        for service_data in main_services_data:
            service = Service(**service_data)
            session.add(service)
            session.commit()
            session.refresh(service)
            main_services.append(service)
            print(f"Created main service: {service.name} (ID: {service.id})")

        # Create head categories for car washing
        car_washing_main = next(ms for ms in main_services if ms.slug == "car-washing")

        head_categories_data = [
            {
                "name": "Interior Services",
                "slug": "interior-services",
                "description": "Interior cleaning and detailing services",
                "category": "interior",
                "icon": "🛋️",
                "is_active": True,
                "parent_service_id": car_washing_main.id,
                "service_type": "head_category"
            },
            {
                "name": "Exterior Services",
                "slug": "exterior-services",
                "description": "Exterior washing and detailing services",
                "category": "exterior",
                "icon": "🚗",
                "is_active": True,
                "parent_service_id": car_washing_main.id,
                "service_type": "head_category"
            }
        ]

        head_categories = []
        for service_data in head_categories_data:
            service = Service(**service_data)
            session.add(service)
            session.commit()
            session.refresh(service)
            head_categories.append(service)
            print(f"Created head category: {service.name} (ID: {service.id})")

        # Create sub-services for car washing - interior
        interior_head = next(hc for hc in head_categories if hc.slug == "interior-services")
        interior_services_data = [
            {
                "name": "Interior Basic Clean",
                "slug": "interior-basic",
                "description": "Basic interior cleaning including vacuuming seats and carpets, wiping down dashboard and surfaces, cleaning windows, and removing surface debris.",
                "detailed_description": "Basic interior cleaning including vacuuming seats and carpets, wiping down dashboard and surfaces, cleaning windows, and removing surface debris. Perfect for regular maintenance.",
                "category": "interior",
                "icon": "🧹",
                "image_path": "/images/services/interior-basic-service.jpg",
                "is_active": True,
                "parent_service_id": interior_head.id,
                "service_type": "sub_category"
            },
            {
                "name": "Interior Vacuum",
                "slug": "interior-vacuum",
                "description": "Thorough vacuuming of seats, carpets, floor mats, and hard-to-reach areas using professional-grade equipment.",
                "detailed_description": "Thorough vacuuming of seats, carpets, floor mats, and hard-to-reach areas using professional-grade equipment. Removes dust, debris, and allergens effectively.",
                "category": "interior",
                "icon": "🧹",
                "image_path": "/images/services/interior-vacuum-service.jpg",
                "is_active": True,
                "parent_service_id": interior_head.id,
                "service_type": "sub_category"
            },
            {
                "name": "Interior Detail",
                "slug": "interior-detail",
                "description": "Comprehensive interior detailing including deep cleaning of seats, carpets, and upholstery, conditioning of leather surfaces.",
                "detailed_description": "Comprehensive interior detailing including deep cleaning of seats, carpets, and upholstery, conditioning of leather surfaces, and complete cabin refresh.",
                "category": "interior",
                "icon": "✨",
                "image_path": "/images/services/interior-detail-service.jpg",
                "is_active": True,
                "parent_service_id": interior_head.id,
                "service_type": "sub_category"
            }
        ]

        # Create sub-services for car washing - exterior
        exterior_head = next(hc for hc in head_categories if hc.slug == "exterior-services")
        exterior_services_data = [
            {
                "name": "Exterior Basic Wash",
                "slug": "exterior-basic",
                "description": "Basic exterior wash including soap wash, rinse, and hand dry. Includes cleaning of wheels and tires.",
                "detailed_description": "Basic exterior wash including soap wash, rinse, and hand dry. Includes cleaning of wheels and tires. Standard wash service for regular maintenance.",
                "category": "exterior",
                "icon": "🚿",
                "image_path": "/images/services/exterior-basic-service.jpg",
                "is_active": True,
                "parent_service_id": exterior_head.id,
                "service_type": "sub_category"
            },
            {
                "name": "Wax & Polish",
                "slug": "exterior-wax",
                "description": "Professional waxing and polishing service that protects your car's paint while providing a deep shine.",
                "detailed_description": "Professional waxing and polishing service that protects your car's paint while providing a deep shine. Includes paint correction and protective coating.",
                "category": "exterior",
                "icon": "✨",
                "image_path": "/images/services/exterior-wax-service.jpg",
                "is_active": True,
                "parent_service_id": exterior_head.id,
                "service_type": "sub_category"
            },
            {
                "name": "Full Exterior Detail",
                "slug": "exterior-detail",
                "description": "Complete exterior detailing including clay bar treatment to remove contaminants, paint correction for swirl marks.",
                "detailed_description": "Complete exterior detailing including clay bar treatment to remove contaminants, paint correction for swirl marks, and protective coating application.",
                "category": "exterior",
                "icon": "💎",
                "image_path": "/images/services/exterior-detail-service.jpg",
                "is_active": True,
                "parent_service_id": exterior_head.id,
                "service_type": "sub_category"
            }
        ]

        # Combine all sub-services for car washing
        car_sub_services_data = interior_services_data + exterior_services_data

        car_sub_services = []
        for service_data in car_sub_services_data:
            service = Service(**service_data)
            session.add(service)
            session.commit()
            session.refresh(service)
            car_sub_services.append(service)
            print(f"Created sub-service: {service.name} (ID: {service.id})")

        # Create house cleaning sub-services
        house_main = next(ms for ms in main_services if ms.slug == "house-cleaning")
        house_services_data = [
            {
                "name": "Kitchen Deep Clean",
                "slug": "deep-kitchen",
                "description": "Comprehensive deep cleaning of kitchen including appliances, cabinets, countertops, sink, and backsplash.",
                "detailed_description": "Comprehensive deep cleaning of kitchen including appliances, cabinets, countertops, sink, and backsplash. Includes degreasing and sanitizing.",
                "category": "cleaning",
                "icon": "🍳",
                "image_path": "/images/services/kitchen-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            },
            {
                "name": "Bathroom Deep Clean",
                "slug": "deep-bathroom",
                "description": "Thorough cleaning of bathroom including toilet, shower, tub, sink, mirrors, and tile surfaces.",
                "detailed_description": "Thorough cleaning of bathroom including toilet, shower, tub, sink, mirrors, and tile surfaces. Includes sanitizing and deodorizing.",
                "category": "cleaning",
                "icon": "🚽",
                "image_path": "/images/services/bathroom-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            },
            {
                "name": "Floor Cleaning",
                "slug": "deep-floor",
                "description": "Deep cleaning and mopping of all floor surfaces including hardwood, tile, laminate, and other materials.",
                "detailed_description": "Deep cleaning and mopping of all floor surfaces including hardwood, tile, laminate, and other materials. Includes scrubbing and polishing.",
                "category": "cleaning",
                "icon": "🧹",
                "image_path": "/images/services/floor-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            },
            {
                "name": "Window Cleaning",
                "slug": "maintenance-windows",
                "description": "Professional cleaning of interior and exterior windows, frames, and sills.",
                "detailed_description": "Professional cleaning of interior and exterior windows, frames, and sills. Includes streak-free finish and frame cleaning.",
                "category": "maintenance",
                "icon": "🪟",
                "image_path": "/images/services/window-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            },
            {
                "name": "Dusting Service",
                "slug": "maintenance-dusting",
                "description": "Comprehensive dusting of all furniture, electronics, blinds, and surfaces throughout the home.",
                "detailed_description": "Comprehensive dusting of all furniture, electronics, blinds, and surfaces throughout the home. Includes ceiling fans and high surfaces.",
                "category": "maintenance",
                "icon": "💨",
                "image_path": "/images/services/dusting-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            },
            {
                "name": "Organizing Service",
                "slug": "maintenance-organizing",
                "description": "Professional organizing and tidying of living spaces, closets, and storage areas.",
                "detailed_description": "Professional organizing and tidying of living spaces, closets, and storage areas. Includes decluttering and arrangement.",
                "category": "maintenance",
                "icon": "📦",
                "image_path": "/images/services/organizing-service.jpg",
                "is_active": True,
                "parent_service_id": house_main.id,
                "service_type": "sub_service"
            }
        ]

        house_sub_services = []
        for service_data in house_services_data:
            service = Service(**service_data)
            session.add(service)
            session.commit()
            session.refresh(service)
            house_sub_services.append(service)
            print(f"Created house sub-service: {service.name} (ID: {service.id})")

        # Create pricing for car washing sub-services
        car_pricing_data = [
            {"sedan": 50.00, "suv": 65.00, "hatchback": 45.00, "bike": 30.00},  # Interior Basic
            {"sedan": 60.00, "suv": 75.00, "hatchback": 55.00, "bike": 35.00},  # Interior Vacuum
            {"sedan": 80.00, "suv": 100.00, "hatchback": 75.00, "bike": 45.00},  # Interior Detail
            {"sedan": 40.00, "suv": 50.00, "hatchback": 35.00, "bike": 25.00},  # Exterior Basic
            {"sedan": 70.00, "suv": 85.00, "hatchback": 65.00, "bike": 40.00},  # Wax & Polish
            {"sedan": 90.00, "suv": 120.00, "hatchback": 85.00, "bike": 50.00},  # Full Exterior Detail
        ]

        for i, prices in enumerate(car_pricing_data):
            pricing = Pricing(
                service_id=car_sub_services[i].id,
                prices=json.dumps(prices)
            )
            session.add(pricing)
            session.commit()
            session.refresh(pricing)
            print(f"Created pricing for car service '{car_sub_services[i].name}' (Service ID: {pricing.service_id})")

        # Create pricing for house cleaning sub-services
        house_pricing_data = [
            {"sedan": 75.00, "suv": 75.00, "hatchback": 75.00, "bike": 75.00},  # Kitchen
            {"sedan": 65.00, "suv": 65.00, "hatchback": 65.00, "bike": 65.00},  # Bathroom
            {"sedan": 55.00, "suv": 55.00, "hatchback": 55.00, "bike": 55.00},  # Floor
            {"sedan": 45.00, "suv": 45.00, "hatchback": 45.00, "bike": 45.00},  # Window
            {"sedan": 35.00, "suv": 35.00, "hatchback": 35.00, "bike": 35.00},  # Dusting
            {"sedan": 85.00, "suv": 85.00, "hatchback": 85.00, "bike": 85.00},  # Organizing
        ]

        for i, prices in enumerate(house_pricing_data):
            pricing = Pricing(
                service_id=house_sub_services[i].id,
                prices=json.dumps(prices)
            )
            session.add(pricing)
            session.commit()
            session.refresh(pricing)
            print(f"Created pricing for house service '{house_sub_services[i].name}' (Service ID: {pricing.service_id})")

        print(f"\nSuccessfully created hierarchical services and pricing!")
        print(f"- {len(main_services)} main services")
        print(f"- {len(head_categories)} head categories")
        print(f"- {len(car_sub_services)} car washing sub-services")
        print(f"- {len(house_sub_services)} house cleaning sub-services")
        print(f"- {len(car_pricing_data) + len(house_pricing_data)} pricing records")
        print("The service hierarchy now matches frontend expectations.")

if __name__ == "__main__":
    print("Initializing hierarchical data for the car wash service...")
    create_hierarchical_data()
    print("Hierarchical data initialization complete!")