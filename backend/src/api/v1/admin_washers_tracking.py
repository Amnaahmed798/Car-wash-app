from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
import uuid
import logging
from pydantic import BaseModel

from ...database import get_session
from ...models.auth_models import User, UserRole, Booking, BookingStatus, UserRead
from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from ...auth.jwt import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()


class WasherTrackingInfo(BaseModel):
    """Schema for washer tracking information"""
    washer_id: str
    full_name: str
    phone_number: Optional[str]
    profile_picture: Optional[str]
    current_latitude: float
    current_longitude: float
    booking_id: str
    booking_location: Optional[str]
    booking_latitude: Optional[float]
    booking_longitude: Optional[float]
    customer_name: str
    service_type: str
    vehicle_type: str
    status: str
    last_updated: datetime


@router.get("/admin/washers/tracking")
async def get_active_tracking(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all washers that are currently ON_THE_WAY with their live locations.
    Used for admin real-time tracking map.
    """
    try:
        # Get all assignments where booking is ON_THE_WAY
        # First, get all bookings with ON_THE_WAY status
        on_the_way_bookings = session.exec(
            select(Booking).where(Booking.status == BookingStatus.ON_THE_WAY)
        ).all()

        tracking_data: List[WasherTrackingInfo] = []

        for booking in on_the_way_bookings:
            # Get all assignments for this booking
            assignments = session.exec(
                select(BookingAssignment).where(BookingAssignment.booking_id == booking.id)
            ).all()

            for assignment in assignments:
                # Get washer details
                washer = session.get(User, assignment.washer_id)
                if not washer or not washer.latitude or not washer.longitude:
                    continue  # Skip if no location data

                # Only include washers that have a location and are assigned to ON_THE_WAY booking
                tracking_info = WasherTrackingInfo(
                    washer_id=str(washer.id),
                    full_name=washer.full_name,
                    phone_number=washer.phone_number,
                    profile_picture=washer.profile_picture,
                    current_latitude=washer.latitude,
                    current_longitude=washer.longitude,
                    booking_id=str(booking.id),
                    booking_location=booking.location,
                    booking_latitude=booking.latitude,
                    booking_longitude=booking.longitude,
                    customer_name=booking.customer.full_name if booking.customer else f"Customer {booking.customer_id}",
                    service_type=booking.service_type,
                    vehicle_type=booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                    status=assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                    last_updated=washer.updated_at or datetime.utcnow()
                )
                tracking_data.append(tracking_info)

        return {
            "status": "success",
            "data": tracking_data,
            "count": len(tracking_data)
        }

    except Exception as e:
        logger.error(f"Error fetching active tracking data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch tracking data: {str(e)}")
