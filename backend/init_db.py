from datetime import datetime
from src.db_schema import ServiceDB
from src.pricing_db import PricingDB
from src.models.service import ServiceCreateRequest
from src.models.pricing import PricingCreateRequest

async def initialize_sample_data():
    """Initialize the database with sample services and pricing data"""

    # Create sample services
    services_data = [
        ServiceCreateRequest(
            slug="basic-wash",
            name="Basic Wash",
            description="Exterior wash and dry",
            category="exterior",
            icon="🚗",
            isActive=True
        ),
        ServiceCreateRequest(
            slug="premium-wash",
            name="Premium Wash",
            description="Exterior wash, interior vacuum, and tire dressing",
            category="exterior",
            icon="✨",
            isActive=True
        ),
        ServiceCreateRequest(
            slug="deluxe-wash",
            name="Deluxe Wash",
            description="Premium wash plus wax and interior detailing",
            category="exterior",
            icon="💎",
            isActive=True
        ),
        ServiceCreateRequest(
            slug="seat-cleaning",
            name="Seat Cleaning",
            description="Deep clean seats and upholstery",
            category="interior",
            icon="салон",
            isActive=True
        ),
        ServiceCreateRequest(
            slug="carpet-detailing",
            name="Carpet Detailing",
            description="Clean and refresh carpets and mats",
            category="interior",
            icon="🧼",
            isActive=True
        )
    ]

    # Create sample pricing data
    pricing_data = [
        PricingCreateRequest(
            serviceId="1",  # Will be updated after service creation
            prices={
                "sedan": 899.00,
                "suv": 1099.00,
                "hatchback": 799.00,
                "bike": 499.00
            }
        ),
        PricingCreateRequest(
            serviceId="2",
            prices={
                "sedan": 1299.00,
                "suv": 1599.00,
                "hatchback": 1199.00,
                "bike": 699.00
            }
        ),
        PricingCreateRequest(
            serviceId="3",
            prices={
                "sedan": 1599.00,
                "suv": 1899.00,
                "hatchback": 1499.00,
                "bike": 899.00
            }
        ),
        PricingCreateRequest(
            serviceId="4",
            prices={
                "sedan": 1099.00,
                "suv": 1299.00,
                "hatchback": 999.00,
                "bike": 599.00
            }
        ),
        PricingCreateRequest(
            serviceId="5",
            prices={
                "sedan": 899.00,
                "suv": 1099.00,
                "hatchback": 799.00,
                "bike": 499.00
            }
        )
    ]

    print("Creating sample services...")
    created_services = []
    for service_data in services_data:
        try:
            service = await ServiceDB.create_service(service_data)
            created_services.append(service)
            print(f"Created service: {service.name}")
        except Exception as e:
            print(f"Error creating service {service_data.name}: {e}")

    print("Creating sample pricing...")
    for pricing_data_item in pricing_data:
        try:
            pricing = await PricingDB.create_pricing(pricing_data_item)
            print(f"Created pricing for service ID: {pricing.serviceId}")
        except Exception as e:
            print(f"Error creating pricing for service ID {pricing_data_item.serviceId}: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(initialize_sample_data())