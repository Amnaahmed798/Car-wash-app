from typing import List, Dict, Optional
from .database import db
from .models.pricing import Pricing, PricingCreateRequest, PricingUpdateRequest

class PricingDB:
    """Database operations for pricing"""

    @staticmethod
    async def create_table():
        """Create the pricing table if it doesn't exist"""
        async with db.get_connection() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS pricing (
                    id SERIAL PRIMARY KEY,
                    service_id INTEGER NOT NULL,
                    prices JSONB NOT NULL, -- Store vehicle type prices as JSON
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE
                );

                -- Create indexes
                CREATE INDEX IF NOT EXISTS idx_pricing_service_id ON pricing(service_id);
                CREATE INDEX IF NOT EXISTS idx_pricing_vehicle_types ON pricing USING gin((prices));
            """)
            print("Pricing table created successfully")

    @staticmethod
    async def create_pricing(pricing_data: PricingCreateRequest) -> Pricing:
        """Create a new pricing record in the database"""
        async with db.get_connection() as conn:
            # For mock implementation, we'll use in-memory storage
            pricing_id = str(conn.pricing_id_counter)
            conn.pricing_id_counter += 1

            pricing = Pricing(
                id=pricing_id,
                serviceId=pricing_data.serviceId,
                prices=pricing_data.prices,
                createdAt=datetime.utcnow(),
                updatedAt=datetime.utcnow()
            )

            conn.pricing_data[pricing_id] = pricing
            return pricing

    @staticmethod
    async def get_pricing_by_service_id(service_id: str) -> Optional[Pricing]:
        """Get pricing for a specific service"""
        async with db.get_connection() as conn:
            # Find pricing by service_id
            for pricing in conn.pricing_data.values():
                if pricing.serviceId == service_id:
                    return pricing
            return None

    @staticmethod
    async def get_pricing_by_vehicle_type(vehicle_type: str) -> List[Pricing]:
        """Get all pricing records filtered by vehicle type"""
        async with db.get_connection() as conn:
            pricings = []
            for pricing in conn.pricing_data.values():
                # Check if the vehicle type exists in the prices
                if vehicle_type in pricing.prices:
                    pricings.append(pricing)
            return pricings

    @staticmethod
    async def update_pricing(service_id: str, update_data: PricingUpdateRequest) -> Optional[Pricing]:
        """Update pricing for a service"""
        async with db.get_connection() as conn:
            # Find the pricing record by service_id
            pricing_to_update = None
            pricing_id_to_update = None
            for pid, pricing in conn.pricing_data.items():
                if pricing.serviceId == service_id:
                    pricing_to_update = pricing
                    pricing_id_to_update = pid
                    break

            if not pricing_to_update:
                return None

            # Update the prices
            pricing_to_update.prices = update_data.prices
            # Update timestamps (in a real implementation)
            pricing_to_update.updatedAt = datetime.utcnow()

            conn.pricing_data[pricing_id_to_update] = pricing_to_update
            return pricing_to_update

    @staticmethod
    async def delete_pricing(service_id: str) -> bool:
        """Delete pricing for a service"""
        async with db.get_connection() as conn:
            # Find and remove the pricing record by service_id
            pricing_id_to_remove = None
            for pid, pricing in conn.pricing_data.items():
                if pricing.serviceId == service_id:
                    pricing_id_to_remove = pid
                    break

            if pricing_id_to_remove:
                del conn.pricing_data[pricing_id_to_remove]
                return True
            return False