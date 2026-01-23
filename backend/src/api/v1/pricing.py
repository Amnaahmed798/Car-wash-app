from fastapi import APIRouter, Query, HTTPException, Depends
from typing import List
from sqlmodel import Session
from ...database import get_session
from ...services.pricing_service import PricingService
from ...services.service_catalog_service import ServiceCatalogService

router = APIRouter()
pricing_service = PricingService()
service_catalog_service = ServiceCatalogService()


@router.get("/pricing")
async def get_pricing(
    vehicle_type: str = Query(..., pattern=r'^(sedan|suv|hatchback|bike)$', description="The vehicle type to get pricing for"),
    session: Session = Depends(get_session)
):
    """
    Get pricing data for all services based on vehicle type
    """
    try:
        # Get pricing data for the specified vehicle type
        pricing_data = await pricing_service.get_pricing_by_vehicle_type(session, vehicle_type)

        return {
            "status": "success",
            "data": pricing_data
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve pricing data: {str(e)}")


@router.post("/selection/confirm")
async def confirm_selections(payload: dict, session: Session = Depends(get_session)):
    """
    Confirm service selections and prepare for next step
    """
    try:
        # Extract required fields from payload
        vehicle_type = payload.get("vehicleType")
        service_ids = payload.get("serviceIds")
        subtotal = payload.get("subtotal")

        # Validate required fields
        if not vehicle_type or vehicle_type not in ['sedan', 'suv', 'hatchback', 'bike']:
            raise HTTPException(status_code=400, detail="Invalid or missing vehicleType. Must be one of: sedan, suv, hatchback, bike")

        if not service_ids or not isinstance(service_ids, list) or len(service_ids) == 0:
            raise HTTPException(status_code=400, detail="Invalid or missing serviceIds. Must be a non-empty list")

        if subtotal is None or subtotal < 0:
            raise HTTPException(status_code=400, detail="Invalid or missing subtotal. Must be a non-negative number")

        # Validate that all service IDs exist
        for service_id in service_ids:
            # Convert to int for database lookup
            service_id_int = int(service_id) if isinstance(service_id, str) else service_id
            service = await service_catalog_service.get_service_by_id(session, service_id_int)
            if not service:
                raise HTTPException(status_code=400, detail=f"Service with ID {service_id} does not exist")

        # Calculate expected subtotal to validate
        service_ids_int = [int(sid) if isinstance(sid, str) else sid for sid in service_ids]
        calculated_subtotal = await pricing_service.calculate_subtotal(session, service_ids_int, vehicle_type)
        if abs(calculated_subtotal - subtotal) > 0.01:  # Allow for small floating point differences
            raise HTTPException(status_code=400, detail="Subtotal does not match calculated value")

        # Return confirmation data
        return {
            "status": "success",
            "data": {
                "confirmationId": f"conf_{hash(str(service_ids) + vehicle_type + str(subtotal)) % 1000000:06d}",
                "nextStepUrl": "/checkout",
                "subtotal": subtotal
            }
        }
    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to confirm selections: {str(e)}")