from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from sqlmodel import Session, select
from ...database import get_session
from ...models.auth_models import Booking, BookingCreate, BookingRead, BookingStatus, User, UserRead,UserRole, UserStatus, VehicleType
from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from ...services.geocoding_service import GeocodingService
from datetime import datetime, timedelta
from sqlalchemy import func
from pydantic import BaseModel
import uuid
from .auth import get_current_user
import logging

logger = logging.getLogger(__name__)

# Define request model for creating a booking
class CreateBookingRequest(BaseModel):
    customer_id: uuid.UUID
    team_size: Optional[int] = 1  # Size of the team requested, defaults to 1
    service_type: str
    vehicle_type: str
    booking_date: str
    booking_time: str
    location: str
    latitude: Optional[float] = None  # GPS coordinates from map selection
    longitude: Optional[float] = None  # GPS coordinates from map selection
    total_amount: float
    customer_name: str
    customer_phone: str
    customer_email: str
    special_instructions: Optional[str] = None
    selected_services: Optional[List[dict]] = []

router = APIRouter()


@router.post("/bookings")
async def create_booking(
    booking_data: CreateBookingRequest,
    current_user: UserRead = Depends(get_current_user),  # Require authentication
    session: Session = Depends(get_session)
):
    """
    Create a new booking
    """
    try:
        # Convert booking_date and booking_time to datetime object
        booking_datetime_str = f"{booking_data.booking_date} {booking_data.booking_time}"
        booking_datetime = datetime.strptime(booking_datetime_str, "%Y-%m-%d %H:%M")

        # For now, remove strict date validation to allow booking to proceed
        # This addresses timezone differences between client and server
        # In production, this should be replaced with proper timezone-aware validation
        current_datetime = datetime.utcnow()
        # Log the comparison for debugging
        print(f"Booking datetime: {booking_datetime}, Current UTC: {current_datetime}, Difference: {booking_datetime - current_datetime}")

        # Validate vehicle type
        try:
            vehicle_type_enum = VehicleType(booking_data.vehicle_type.lower())
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid vehicle type. Valid types are: {[e.value for e in VehicleType]}")

        # Use the authenticated user's ID instead of accepting customer_id from the request
        # This prevents users from creating bookings for other users
        new_booking = Booking(
            customer_id=current_user.id,
            team_size=booking_data.team_size,  # Store team size requested
            service_type=booking_data.service_type,
            vehicle_type=vehicle_type_enum,
            status=BookingStatus.PENDING,
            booking_date=booking_datetime,
            total_amount=booking_data.total_amount,
            selected_services=booking_data.selected_services or [],  # Store selected services
            location=booking_data.location,  # Store location provided during booking
            latitude=booking_data.latitude,  # Store GPS coordinates from frontend
            longitude=booking_data.longitude,  # Store GPS coordinates from frontend
        )

        # If GPS coordinates are provided from frontend, use them directly
        if booking_data.latitude and booking_data.longitude:
            logger.info(f"Using GPS coordinates from frontend: ({booking_data.latitude}, {booking_data.longitude})")
        # Otherwise, try to geocode the location to get coordinates
        elif booking_data.location:
            geocoding_service = GeocodingService()
            try:
                coords = await geocoding_service.geocode_address(booking_data.location)
                if coords:
                    lat, lon = coords
                    new_booking.latitude = lat
                    new_booking.longitude = lon
                    logger.info(f"Successfully geocoded booking location: {booking_data.location} -> ({lat}, {lon})")
                else:
                    logger.warning(f"Could not geocode booking location: {booking_data.location}")
            except Exception as e:
                logger.warning(f"Geocoding error for booking location '{booking_data.location}': {str(e)}")

        session.add(new_booking)
        session.commit()
        session.refresh(new_booking)

        # Return the created booking
        return {
            "status": "success",
            "data": BookingRead.from_orm(new_booking) if hasattr(BookingRead, 'from_orm') else new_booking
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create booking: {str(e)}")


@router.get("/bookings/user")
async def get_user_bookings(
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get bookings for the current user
    """
    try:
        # Get bookings for the current user
        bookings = session.exec(
            select(Booking)
            .where(Booking.customer_id == current_user.id)
        ).all()

        # Convert bookings to dictionaries and create BookingRead instances
        booking_dicts = []
        for booking in bookings:
            booking_dict = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "washer_id": booking.washer_id,
                "team_size": booking.team_size,
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                "booking_date": booking.booking_date,
                "assigned_at": booking.assigned_at,
                "accepted_at": booking.accepted_at,
                "completed_at": booking.completed_at,
                "total_amount": booking.total_amount,
                "selected_services": booking.selected_services or [],  # Use the model field
                "location": booking.location,  # Include location
                "created_at": booking.created_at,
                "updated_at": booking.updated_at,
            }
            booking_dicts.append(BookingRead(**booking_dict))

        return {
            "status": "success",
            "data": booking_dicts
        }
    except Exception as e:
        import traceback
        print(f"Error retrieving bookings: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.get("/admin/bookings")
async def get_all_bookings(session: Session = Depends(get_session)):
    """
    Get all bookings for admin dashboard with detailed washer assignment information
    """
    try:
        bookings = session.exec(select(Booking)).all()

        # Convert bookings to dictionaries and create BookingRead instances
        booking_dicts = []
        for booking in bookings:
            # Get customer information for this booking
            customer = session.get(User, booking.customer_id)
            customer_name = f"Customer {booking.customer_id}" if booking.customer_id else "Unknown Customer"
            customer_phone = ""
            customer_location = ""
            customer_car_details = ""

            if customer:
                customer_name = getattr(customer, 'full_name', f"Customer {booking.customer_id}")
                customer_phone = getattr(customer, 'phone_number', '')
                customer_location = getattr(customer, 'service_area', '')
                customer_car_details = getattr(customer, 'vehicle_details', {})

            # Get assignments for this booking with status and washer details
            assignments = session.exec(
                select(BookingAssignment)
                .where(BookingAssignment.booking_id == booking.id)
            ).all()

            assigned_washer_ids = [str(assignment.washer_id) for assignment in assignments]
            confirmed_washer_ids = [
                str(assignment.washer_id) for assignment in assignments
                if assignment.status == BookingAssignmentStatus.CONFIRMED
            ]

            # Build detailed washer assignments with user info
            assigned_washers_details = []
            for assignment in assignments:
                washer_user = session.get(User, assignment.washer_id)
                if washer_user:
                    assigned_washers_details.append({
                        "washer_id": str(assignment.washer_id),
                        "full_name": washer_user.full_name,
                        "service_area": washer_user.service_area or '',
                        "phone_number": washer_user.phone_number or '',
                        "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                        "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None
                    })
                else:
                    # Washer user not found, still include with basic info
                    assigned_washers_details.append({
                        "washer_id": str(assignment.washer_id),
                        "full_name": "Unknown Washer",
                        "service_area": "",
                        "phone_number": "",
                        "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                        "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None
                    })

            # Extract time from booking date if available
            booking_time = ""
            if booking.booking_date:
                try:
                    booking_time = booking.booking_date.strftime("%H:%M")
                except:
                    booking_time = ""

            # Format selected services as readable text
            selected_services_list = booking.selected_services or []
            if selected_services_list:
                # Extract service names if they're dictionaries
                service_names = []
                for svc in selected_services_list:
                    if isinstance(svc, dict):
                        service_names.append(svc.get('name', str(svc)))
                    else:
                        service_names.append(str(svc))
                selected_services_text = ", ".join(service_names)
            else:
                selected_services_text = "No services selected"

            # Handle location and car details with better fallbacks
            # Prioritize booking-specific location over customer's service area
            location = booking.location if booking.location else customer_location if customer_location else "Address not provided"
            car_details = customer_car_details if customer_car_details else "Car details not provided"

            # Calculate assignment status
            total_required = booking.team_size or 1
            confirmed_count = len(confirmed_washer_ids)

            booking_dict = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "customer_name": customer_name,
                "customer_phone": customer_phone,
                "washer_id": booking.washer_id,
                "team_size": booking.team_size,
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                "booking_date": booking.booking_date,
                "booking_time": booking_time,
                "assigned_at": booking.assigned_at,
                "accepted_at": booking.accepted_at,
                "completed_at": booking.completed_at,
                "total_amount": booking.total_amount,
                "selected_services": selected_services_list,
                "selected_services_text": selected_services_text,
                "location": location,
                "car_details": car_details,
                "assigned_washers": assigned_washer_ids,
                "assigned_washers_details": assigned_washers_details,
                "assignment_status": {
                    "confirmed_washers": confirmed_washer_ids,
                    "total_required": total_required,
                    "confirmed_count": confirmed_count,
                    "is_fully_confirmed": confirmed_count >= total_required
                },
                "created_at": booking.created_at,
                "updated_at": booking.updated_at,
            }
            # Use dictionary instead of BookingRead for expanded data
            booking_dicts.append(booking_dict)

        return {
            "status": "success",
            "data": booking_dicts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.get("/admin/bookings/{status}")
async def get_bookings_by_status(status: str, session: Session = Depends(get_session)):
    """
    Get bookings by status for admin dashboard with detailed washer assignment information
    Supports both American (canceled) and British (cancelled) spellings
    """
    try:
        # Validate status - support both spellings for cancellation
        valid_statuses = ["PENDING", "ACCEPTED", "IN_PROGRESS", "COMPLETED", "CANCELLED", "CANCELED"]
        upper_status = status.upper()

        # Normalize 'CANCELED' to 'CANCELLED' for database lookup
        if upper_status == "CANCELED":
            upper_status = "CANCELLED"

        if upper_status not in [s for s in valid_statuses if s != "CANCELED"]:  # Exclude CANCELED since it gets normalized
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Get bookings with the specified status
        bookings = session.exec(
            select(Booking).where(Booking.status == BookingStatus[upper_status])
        ).all()

        # Convert bookings to dictionaries and create BookingRead instances
        booking_dicts = []
        for booking in bookings:
            # Get customer information for this booking
            customer = session.get(User, booking.customer_id)
            customer_name = f"Customer {booking.customer_id}" if booking.customer_id else "Unknown Customer"
            customer_phone = ""
            customer_location = ""
            customer_car_details = ""

            if customer:
                customer_name = getattr(customer, 'full_name', f"Customer {booking.customer_id}")
                customer_phone = getattr(customer, 'phone_number', '')
                customer_location = getattr(customer, 'service_area', '')
                customer_car_details = getattr(customer, 'vehicle_details', {})

            # Get assignments for this booking with status and washer details
            assignments = session.exec(
                select(BookingAssignment)
                .where(BookingAssignment.booking_id == booking.id)
            ).all()

            assigned_washer_ids = [str(assignment.washer_id) for assignment in assignments]
            confirmed_washer_ids = [
                str(assignment.washer_id) for assignment in assignments
                if assignment.status == BookingAssignmentStatus.CONFIRMED
            ]

            # Build detailed washer assignments with user info
            assigned_washers_details = []
            for assignment in assignments:
                washer_user = session.get(User, assignment.washer_id)
                if washer_user:
                    assigned_washers_details.append({
                        "washer_id": str(assignment.washer_id),
                        "full_name": washer_user.full_name,
                        "service_area": washer_user.service_area or '',
                        "phone_number": washer_user.phone_number or '',
                        "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                        "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None
                    })
                else:
                    assigned_washers_details.append({
                        "washer_id": str(assignment.washer_id),
                        "full_name": "Unknown Washer",
                        "service_area": "",
                        "phone_number": "",
                        "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                        "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None
                    })

            # Extract time from booking date if available
            booking_time = ""
            if booking.booking_date:
                try:
                    booking_time = booking.booking_date.strftime("%H:%M")
                except:
                    booking_time = ""

            # Format selected services as readable text
            selected_services_list = booking.selected_services or []
            if selected_services_list:
                # Extract service names if they're dictionaries
                service_names = []
                for svc in selected_services_list:
                    if isinstance(svc, dict):
                        service_names.append(svc.get('name', str(svc)))
                    else:
                        service_names.append(str(svc))
                selected_services_text = ", ".join(service_names)
            else:
                selected_services_text = "No services selected"

            # Handle location and car details with better fallbacks
            # Prioritize booking-specific location over customer's service area
            location = booking.location if booking.location else customer_location if customer_location else "Address not provided"
            car_details = customer_car_details if customer_car_details else "Car details not provided"

            # Calculate assignment status
            total_required = booking.team_size or 1
            confirmed_count = len(confirmed_washer_ids)

            booking_dict = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "customer_name": customer_name,
                "customer_phone": customer_phone,
                "washer_id": booking.washer_id,
                "team_size": booking.team_size,
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                "booking_date": booking.booking_date,
                "booking_time": booking_time,
                "assigned_at": booking.assigned_at,
                "accepted_at": booking.accepted_at,
                "completed_at": booking.completed_at,
                "total_amount": booking.total_amount,
                "selected_services": selected_services_list,
                "selected_services_text": selected_services_text,
                "location": location,
                "car_details": car_details,
                "assigned_washers": assigned_washer_ids,
                "assigned_washers_details": assigned_washers_details,
                "assignment_status": {
                    "confirmed_washers": confirmed_washer_ids,
                    "total_required": total_required,
                    "confirmed_count": confirmed_count,
                    "is_fully_confirmed": confirmed_count >= total_required
                },
                "created_at": booking.created_at,
                "updated_at": booking.updated_at,
            }
            booking_dicts.append(booking_dict)

        return {
            "status": "success",
            "data": booking_dicts
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.get("/admin/bookings/summary")
async def get_booking_summary(session: Session = Depends(get_session)):
    """
    Get booking summary for admin dashboard analytics
    """
    try:
        # Get all bookings
        all_bookings = session.exec(select(Booking)).all()

        # Count by status
        status_counts = {}
        for booking in all_bookings:
            status = booking.status.value
            status_counts[status] = status_counts.get(status, 0) + 1

        # Get bookings for the last 6 months for trend analysis
        six_months_ago = datetime.utcnow() - timedelta(days=180)
        monthly_bookings = session.exec(
            select(Booking)
            .where(Booking.booking_date >= six_months_ago)
        ).all()

        # Group by month for trend analysis
        monthly_data = {}
        for booking in monthly_bookings:
            month_key = booking.booking_date.strftime("%Y-%m")
            if month_key not in monthly_data:
                monthly_data[month_key] = {"bookings": 0, "revenue": 0.0}
            monthly_data[month_key]["bookings"] += 1
            monthly_data[month_key]["revenue"] += booking.total_amount

        # Format for chart display (last 6 months)
        analytics_data = []
        for i in range(6):
            month_date = datetime.utcnow() - timedelta(days=i*30)
            month_key = month_date.strftime("%b")
            year_month = month_date.strftime("%Y-%m")

            data = monthly_data.get(year_month, {"bookings": 0, "revenue": 0.0})
            analytics_data.append({
                "name": month_key,
                "bookings": data["bookings"],
                "revenue": data["revenue"]
            })

        # Reverse to show oldest first for charts
        analytics_data.reverse()

        return {
            "status": "success",
            "data": {
                "total_bookings": len(all_bookings),
                "status_counts": status_counts,
                "analytics_data": analytics_data,
                "total_revenue": sum(b.total_amount for b in all_bookings)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve booking summary: {str(e)}")


@router.put("/admin/bookings/{booking_id}/status")
async def update_booking_status(
    booking_id: int,
    status_data: dict,
    session: Session = Depends(get_session)
):
    """
    Update booking status by admin
    """
    try:
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Validate status
        valid_statuses = ["PENDING", "TEAM_FORMED", "ON_THE_WAY", "ASSIGNED", "ACCEPTED", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
        new_status = status_data.get("status", "").upper()
        if new_status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Update status
        booking.status = BookingStatus[new_status]  # Use enum to set the status
        booking.updated_at = datetime.utcnow()

        # Set timestamps based on status changes
        if new_status == "ACCEPTED" and not booking.accepted_at:
            booking.accepted_at = datetime.utcnow()
        elif new_status == "IN_PROGRESS" and not booking.assigned_at:
            booking.assigned_at = datetime.utcnow()
        elif new_status == "COMPLETED":
            booking.completed_at = datetime.utcnow()

        # Sync assignment status with booking status when booking goes ON_THE_WAY
        if new_status == "ON_THE_WAY":
            from ...models.booking_assignment import BookingAssignmentStatus
            assignments = session.exec(
                select(BookingAssignment).where(BookingAssignment.booking_id == booking_id)
            ).all()
            for assignment in assignments:
                # Update assignment to ON_THE_WAY if it's CONFIRMED or TEAM_FORMED
                if assignment.status in [BookingAssignmentStatus.CONFIRMED, BookingAssignmentStatus.TEAM_FORMED]:
                    assignment.status = BookingAssignmentStatus.ON_THE_WAY
                    session.add(assignment)

        session.add(booking)
        session.commit()
        session.refresh(booking)

        booking_dict = BookingRead(
            id=booking.id,
            customer_id=booking.customer_id,
            washer_id=booking.washer_id,
            team_size=booking.team_size,
            service_type=booking.service_type,
            vehicle_type=booking.vehicle_type,
            status=booking.status,
            booking_date=booking.booking_date,
            assigned_at=booking.assigned_at,
            accepted_at=booking.accepted_at,
            completed_at=booking.completed_at,
            total_amount=booking.total_amount,
            location=booking.location,  # Include location
            created_at=booking.created_at,
            updated_at=booking.updated_at
        )

        return {
            "status": "success",
            "data": booking_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update booking status: {str(e)}")


@router.put("/bookings/{booking_id}/cancel")
async def cancel_booking(
    booking_id: uuid.UUID,
    session: Session = Depends(get_session)
):
    """
    Cancel a booking by customer
    """
    try:
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Only allow cancellation if the booking is still pending
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Only pending bookings can be cancelled")

        # Update status to cancelled
        booking.status = BookingStatus.CANCELLED
        booking.updated_at = datetime.utcnow()

        session.add(booking)
        session.commit()
        session.refresh(booking)

        return {
            "status": "success",
            "message": "Booking cancelled successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to cancel booking: {str(e)}")


@router.get("/bookings/{booking_id}")
async def get_booking_by_id(
    booking_id: uuid.UUID,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific booking by ID for the current user
    """
    try:
        # Fetch the booking
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Check if the current user owns this booking
        if str(booking.customer_id) != str(current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized to view this booking")

        # Get assignments for this booking
        assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
        ).all()

        assigned_washer_ids = [str(assignment.washer_id) for assignment in assignments]

        # Fetch washer details for assigned washers
        assigned_washers = []
        if assigned_washer_ids:
            washers = session.exec(
                select(User).where(User.id.in_([uuid.UUID(wid) for wid in assigned_washer_ids]))
            ).all()
            assigned_washers = [
                {
                    "id": str(w.id),
                    "full_name": w.full_name,
                    "profile_picture": w.profile_picture,
                    "service_area": w.service_area,
                    "phone_number": w.phone_number,
                }
                for w in washers
            ]

        # Format the booking data
        booking_dict = BookingRead(
            id=booking.id,
            customer_id=booking.customer_id,
            washer_id=booking.washer_id,
            team_size=booking.team_size,  # Include team size
            service_type=booking.service_type,
            vehicle_type=booking.vehicle_type,
            status=booking.status,
            booking_date=booking.booking_date,
            assigned_at=booking.assigned_at,
            accepted_at=booking.accepted_at,
            completed_at=booking.completed_at,
            total_amount=booking.total_amount,
            selected_services=booking.selected_services or [],  # Include selected services
            location=booking.location,  # Include location
            created_at=booking.created_at,
            updated_at=booking.updated_at,
        )

        booking_response = booking_dict.dict()
        booking_response['assigned_washers'] = assigned_washers

        return {
            "status": "success",
            "data": booking_response
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Error retrieving booking {booking_id}:\n{error_details}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve booking: {str(e)}")


@router.get("/washers/bookings")
async def get_washer_bookings(
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get bookings for the current washer (available and assigned)
    """
    try:
        # Check if user is a washer
        if current_user.role != UserRole.WASHER:
            raise HTTPException(status_code=403, detail="Only washers can access this endpoint")

        # Get bookings where washer is assigned through the assignment table
        assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.washer_id == current_user.id)
        ).all()

        assigned_booking_ids = [assignment.booking_id for assignment in assignments]

        # Get bookings with customer information using selectinload to eagerly load the customer relationship
        all_bookings = session.exec(select(Booking)).all()

        # Format the bookings to include team information
        formatted_bookings = []
        for booking in all_bookings:
            # Get all assignments for this booking
            booking_assignments = session.exec(
                select(BookingAssignment)
                .where(BookingAssignment.booking_id == booking.id)
            ).all()

            assigned_washer_ids = [str(assignment.washer_id) for assignment in booking_assignments]

            # Determine if this booking is assigned to the current washer
            is_assigned = booking.id in assigned_booking_ids

            # Only show open bookings that aren't assigned to current washer,
            # or bookings that are assigned to current washer
            if booking.status == BookingStatus.PENDING and not is_assigned:
                # Show open bookings that aren't assigned to current washer
                pass  # Show this booking
            elif booking.status != BookingStatus.PENDING and is_assigned:
                # Show bookings that are assigned to current washer and have other statuses
                pass  # Show this booking
            elif booking.status == BookingStatus.PENDING and is_assigned:
                # Skip if it's pending but already assigned to current washer (they joined it)
                continue
            else:
                # Skip if it's not pending and not assigned to current washer
                continue

            # Get customer information for this booking
            customer = session.get(User, booking.customer_id)
            customer_name = f"Customer {booking.customer_id}" if booking.customer_id else "Unknown Customer"
            customer_phone = ""

            if customer:
                customer_name = getattr(customer, 'full_name', f"Customer {booking.customer_id}")
                customer_phone = getattr(customer, 'phone_number', '')

            booking_dict = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "customer_name": customer_name,
                "customer_phone": customer_phone,
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type.value,
                "booking_date": booking.booking_date.isoformat() if booking.booking_date else None,
                "booking_time": booking.booking_date.strftime("%H:%M") if booking.booking_date else None,
                "location": "",  # Add location if available in your model
                "total_amount": booking.total_amount,
                "status": booking.status.value,
                "required_washers": booking.team_size or 1,  # Use team_size field
                "assigned_washers": assigned_washer_ids,
                "current_team_count": len(assigned_washer_ids),
                "created_at": booking.created_at.isoformat() if booking.created_at else None,
                "updated_at": booking.updated_at.isoformat() if booking.updated_at else None
            }
            formatted_bookings.append(booking_dict)

        return {
            "status": "success",
            "data": formatted_bookings
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.post("/washers/bookings/{booking_id}/join")
async def join_booking(
    booking_id: uuid.UUID,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Join a booking as a washer
    """
    try:
        # Check if user is a washer
        if current_user.role != UserRole.WASHER:
            raise HTTPException(status_code=403, detail="Only washers can join bookings")

        # Get the booking
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Check if booking is open for joining
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Booking is not available for joining")

        # Check if washer is already assigned to this booking
        existing_assignment = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
            .where(BookingAssignment.washer_id == current_user.id)
        ).first()

        if existing_assignment:
            raise HTTPException(status_code=400, detail="You are already assigned to this booking")

        # Check if the team is already full
        current_assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
        ).all()

        if len(current_assignments) >= booking.team_size:
            raise HTTPException(status_code=400, detail="Booking team is already full")

        # Create new assignment
        assignment = BookingAssignment(
            booking_id=booking_id,
            washer_id=current_user.id,
            status="CONFIRMED"
        )

        session.add(assignment)

        # Check if team is now complete
        updated_assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
        ).all()

        if len(updated_assignments) >= booking.team_size:
            # Update booking status to TEAM_FORMED when team is complete
            booking.status = BookingStatus.TEAM_FORMED
            booking.updated_at = datetime.utcnow()

        session.add(booking)
        session.commit()
        session.refresh(booking)

        return {
            "status": "success",
            "message": "Successfully joined the booking",
            "data": {
                "booking_id": booking.id,
                "status": booking.status.value,
                "team_complete": len(updated_assignments) >= booking.team_size
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to join booking: {str(e)}")


@router.delete("/washers/bookings/{booking_id}/leave")
async def leave_booking(
    booking_id: uuid.UUID,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Leave a booking as a washer
    """
    try:
        # Check if user is a washer
        if current_user.role != UserRole.WASHER:
            raise HTTPException(status_code=403, detail="Only washers can leave bookings")

        # Get the booking
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Check if washer is assigned to this booking
        assignment = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
            .where(BookingAssignment.washer_id == current_user.id)
        ).first()

        if not assignment:
            raise HTTPException(status_code=400, detail="You are not assigned to this booking")

        # Check if booking status allows leaving (before service starts)
        if booking.status in [BookingStatus.IN_PROGRESS, BookingStatus.COMPLETED]:
            raise HTTPException(status_code=400, detail="Cannot leave booking once service has started")

        # Remove assignment
        session.delete(assignment)

        # Check if this affects the team status
        remaining_assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
        ).all()

        # If team was formed but now has fewer members than required, revert status
        if booking.status == BookingStatus.TEAM_FORMED and len(remaining_assignments) < booking.team_size:
            booking.status = BookingStatus.PENDING  # Reset to pending since team is incomplete

        booking.updated_at = datetime.utcnow()
        session.add(booking)
        session.commit()

        return {
            "status": "success",
            "message": "Successfully left the booking"
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to leave booking: {str(e)}")


@router.post("/admin/bookings/{booking_id}/assign")
async def assign_booking_to_washers(
    booking_id: uuid.UUID,
    request_data: dict,  # Expecting a dict with washer_ids key
    current_user: UserRead = Depends(get_current_user),  # Require authentication
    session: Session = Depends(get_session)
):
    """
    Assign a booking to specific washers by admin
    """
    try:
        # Check if user is admin
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(status_code=403, detail="Only admins can assign bookings to washers")

        # Extract washer_ids and optional estimated_duration_minutes from request data
        washer_ids = request_data.get('washer_ids', [])
        estimated_duration_minutes = request_data.get('estimated_duration_minutes')  # Optional, per booking

        # Validate washer_ids is a list
        if not isinstance(washer_ids, list):
            raise HTTPException(status_code=400, detail="washer_ids must be a list")

        # Validate estimated_duration_minutes if provided
        if estimated_duration_minutes is not None:
            if not isinstance(estimated_duration_minutes, int) or estimated_duration_minutes <= 0:
                raise HTTPException(status_code=400, detail="estimated_duration_minutes must be a positive integer")

        # Get the booking
        booking = session.get(Booking, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Validate that the booking is in PENDING status
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Only PENDING bookings can be assigned")

        # Convert washer IDs to UUIDs and validate they exist as washers
        washer_uuids = []
        for washer_id_str in washer_ids:
            try:
                washer_id = uuid.UUID(washer_id_str)
                washer_uuids.append(washer_id)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid washer ID format: {washer_id_str}")

        # Validate each washer exists and is approved
        for washer_id in washer_uuids:
            # Check if washer exists and is approved
            washer = session.get(User, washer_id)
            if not washer:
                raise HTTPException(status_code=404, detail=f"Washer not found: {washer_id}")

            if washer.role != UserRole.WASHER:
                raise HTTPException(status_code=400, detail=f"User {washer_id} is not a washer")

            if washer.status != UserStatus.APPROVED:
                raise HTTPException(status_code=400, detail=f"Washer {washer_id} is not approved")

        # Check if the number of washers matches the required team size
        if len(washer_uuids) != booking.team_size:
            raise HTTPException(
                status_code=400,
                detail=f"Number of washers ({len(washer_uuids)}) does not match required team size ({booking.team_size})"
            )

        # Check if any of the washers are already assigned to this booking
        for washer_id in washer_uuids:
            existing_assignment = session.exec(
                select(BookingAssignment)
                .where(BookingAssignment.booking_id == booking_id)
                .where(BookingAssignment.washer_id == washer_id)
            ).first()

            if existing_assignment:
                raise HTTPException(status_code=400, detail=f"Washer {washer_id} is already assigned to this booking")

        # Create assignments for each washer with ASSIGNED status (assigned by admin, waiting for acceptance)
        for washer_id in washer_uuids:
            assignment = BookingAssignment(
                booking_id=booking_id,
                washer_id=washer_id,
                status=BookingAssignmentStatus.ASSIGNED,
                estimated_duration_minutes=estimated_duration_minutes,
                assigned_at=datetime.utcnow()
            )
            session.add(assignment)

        # Update booking status to ASSIGNED when washers are assigned
        booking.status = BookingStatus.ASSIGNED
        booking.assigned_at = datetime.utcnow()
        booking.updated_at = datetime.utcnow()

        session.add(booking)
        session.commit()

        # Get updated booking data for response
        # Get customer information for this booking
        customer = session.get(User, booking.customer_id)
        customer_name = f"Customer {booking.customer_id}" if booking.customer_id else "Unknown Customer"
        customer_phone = ""
        customer_location = ""
        customer_car_details = ""

        if customer:
            customer_name = getattr(customer, 'full_name', f"Customer {booking.customer_id}")
            customer_phone = getattr(customer, 'phone_number', '')
            customer_location = getattr(customer, 'service_area', '')
            customer_car_details = getattr(customer, 'vehicle_details', {})

        # Get assignments for this booking
        assignments = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == booking_id)
        ).all()

        assigned_washer_ids = [str(assignment.washer_id) for assignment in assignments]

        # Extract time from booking date if available
        booking_time = ""
        if booking.booking_date:
            try:
                booking_time = booking.booking_date.strftime("%H:%M")
            except:
                booking_time = ""

        # Format selected services as readable text
        selected_services_list = booking.selected_services or []
        if selected_services_list:
            # Extract service names if they're dictionaries
            service_names = []
            for svc in selected_services_list:
                if isinstance(svc, dict):
                    service_names.append(svc.get('name', str(svc)))
                else:
                    service_names.append(str(svc))
            selected_services_text = ", ".join(service_names)
        else:
            selected_services_text = "No services selected"

        # Handle location and car details with better fallbacks
        # Prioritize booking-specific location over customer's service area
        location = booking.location if booking.location else customer_location if customer_location else "Address not provided"
        car_details = customer_car_details if customer_car_details else "Car details not provided"

        booking_dict = {
            "id": booking.id,
            "customer_id": booking.customer_id,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "washer_id": booking.washer_id,
            "team_size": booking.team_size,
            "service_type": booking.service_type,
            "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
            "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
            "booking_date": booking.booking_date,
            "booking_time": booking_time,
            "assigned_at": booking.assigned_at,
            "accepted_at": booking.accepted_at,
            "completed_at": booking.completed_at,
            "total_amount": booking.total_amount,
            "selected_services": selected_services_list,
            "selected_services_text": selected_services_text,
            "location": location,
            "car_details": car_details,
            "assigned_washers": assigned_washer_ids,
            "created_at": booking.created_at,
            "updated_at": booking.updated_at,
        }

        return {
            "status": "success",
            "message": f"Successfully assigned {len(washer_uuids)} washer(s) to booking",
            "data": booking_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to assign booking to washers: {str(e)}")


@router.get("/admin/users")
async def get_all_users(session: Session = Depends(get_session)):
    """
    Get all users for admin dashboard
    """
    try:
        users = session.exec(select(User)).all()
        users_data = []
        for user in users:
            user_dict = user.dict()
            user_dict["role"] = user.role.value
            user_dict["status"] = user.status.value
            users_data.append(user_dict)

        return {
            "status": "success",
            "data": users_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve users: {str(e)}")


@router.get("/admin/users/summary")
async def get_user_summary(session: Session = Depends(get_session)):
    """
    Get user summary for admin dashboard analytics
    """
    try:
        users = session.exec(select(User)).all()

        # Count by role
        role_counts = {"CUSTOMER": 0, "WASHER": 0, "ADMIN": 0}
        status_counts = {}

        for user in users:
            role_counts[user.role.value] = role_counts.get(user.role.value, 0) + 1
            status_val = user.status.value
            status_counts[status_val] = status_counts.get(status_val, 0) + 1

        # Get user growth over time
        user_growth = session.exec(
            select(
                func.date_trunc('month', User.created_at).label('month'),
                func.count(User.id).label('count')
            )
            .group_by(func.date_trunc('month', User.created_at))
            .order_by(func.date_trunc('month', User.created_at))
        ).all()

        return {
            "status": "success",
            "data": {
                "total_users": len(users),
                "role_counts": role_counts,
                "status_counts": status_counts,
                "user_growth": [{"month": str(row.month), "count": row.count} for row in user_growth]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve user summary: {str(e)}")