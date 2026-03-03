from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, WebSocket, WebSocketDisconnect
from typing import List, Optional
from datetime import datetime, date, timedelta
from sqlmodel import Session, select
from pydantic import BaseModel
import uuid
import logging
import os
import shutil
import json
import asyncio
from pathlib import Path
from ...database import get_session
from ...models.auth_models import User, UserRead, UserRole
from ...models.auth_models import Booking, BookingStatus
from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from ...models.washer_models import BookingRead
from ...auth.jwt import get_current_user, decode_jwt_token
from ...services.washer_service import WasherService
from ...services.geocoding_service import GeocodingService
from .websocket_manager import manager as admin_manager

logger = logging.getLogger(__name__)

router = APIRouter()


class WasherConnectionManager:
    """Manages WebSocket connections for washers"""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, washer_id: str):
        await websocket.accept()
        self.active_connections[washer_id] = websocket
        logger.info(f"Washer WebSocket connected: {washer_id}")

    def disconnect(self, washer_id: str):
        if washer_id in self.active_connections:
            del self.active_connections[washer_id]
            logger.info(f"Washer WebSocket disconnected: {washer_id}")

    async def send_to_washer(self, washer_id: str, message: dict):
        """Send message to a specific washer"""
        if washer_id in self.active_connections:
            try:
                await self.active_connections[washer_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending to washer {washer_id}: {e}")


washer_manager = WasherConnectionManager()

@router.get("/washer/dashboard")
async def get_washer_dashboard(
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get washer dashboard overview data
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        washer_service = WasherService(session)
        dashboard_data = washer_service.get_dashboard_overview(current_user.id)

        return {
            "status": "success",
            "data": dashboard_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard data: {str(e)}")


@router.get("/washer/bookings")
async def get_washer_bookings(
    status: Optional[BookingStatus] = None,
    limit: int = 20,
    offset: int = 0,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get bookings assigned to the current washer (only assigned jobs).
    Includes detailed assignment status for team-based bookings.
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Get bookings assigned to this washer via BookingAssignment
        assignment_query = select(BookingAssignment).where(
            BookingAssignment.washer_id == current_user.id
        )
        assignments = session.exec(assignment_query).all()
        assigned_booking_ids = list(set([assignment.booking_id for assignment in assignments]))

        # Get assigned bookings for this washer
        all_bookings = []
        if assigned_booking_ids:
            if status:
                # Get assigned bookings with the specified status
                assigned_bookings_query = select(Booking).where(
                    (Booking.id.in_(assigned_booking_ids)) &
                    (Booking.status == status)
                )
            else:
                # Get all assigned bookings regardless of status
                assigned_bookings_query = select(Booking).where(
                    Booking.id.in_(assigned_booking_ids)
                )

            all_bookings = session.exec(assigned_bookings_query).all()

        # Sort bookings by date - upcoming first (future dates), then past (past dates)
        from datetime import datetime
        current_datetime = datetime.utcnow()

        # Sort by date: upcoming bookings first (future dates are greater than current date), then past bookings (past dates are less than current date)
        all_bookings.sort(key=lambda b: (
            (b.booking_date or datetime.min) < current_datetime,  # False for upcoming, True for past
            (b.booking_date or datetime.min)  # Sort dates in ascending order within each group
        ))

        # Apply pagination manually
        start_idx = offset
        end_idx = offset + limit
        paginated_bookings = all_bookings[start_idx:end_idx]

        # Convert to response format
        bookings_data = []
        for booking in paginated_bookings:
            # Get all assignments for this booking
            all_assignments_query = select(BookingAssignment).where(
                BookingAssignment.booking_id == booking.id
            )
            all_assignments = session.exec(all_assignments_query).all()

            # Build assignment details
            assigned_washer_ids = [str(assignment.washer_id) for assignment in all_assignments]
            confirmed_washer_ids = [
                str(assignment.washer_id) for assignment in all_assignments
                if assignment.status == BookingAssignmentStatus.CONFIRMED
            ]

            # Calculate confirmation progress
            total_required = booking.team_size or 1
            confirmed_count = len(confirmed_washer_ids)

            # Safely get customer name and phone
            customer_name = "Unknown Customer"
            customer_phone = ""
            location = ""
            selected_services_text = ""

            if hasattr(booking, 'customer') and booking.customer:
                customer_name = getattr(booking.customer, 'full_name', 'Unknown Customer')
                customer_phone = getattr(booking.customer, 'phone_number', '')

                # Try to get address/location from customer if available
                customer_address = getattr(booking.customer, 'address', None)
                if customer_address:
                    location = f"{customer_address}"

            # Extract booking time from booking_date
            booking_time = booking.booking_date.strftime("%H:%M") if booking.booking_date else None

            # Extract car details and selected services from selected_services if available
            car_details = ""
            if hasattr(booking, 'selected_services') and booking.selected_services:
                services_list = booking.selected_services if isinstance(booking.selected_services, list) else []

                # Build a string of selected services for display
                service_names = []
                for service in services_list:
                    if isinstance(service, dict):
                        service_name = service.get('name', service.get('service_name', ''))
                        if service_name:
                            service_names.append(service_name)
                        car_details = service.get('details', service.get('car_details', car_details))

                if service_names:
                    selected_services_text = ", ".join(service_names)

                if not car_details:
                    for service in services_list:
                        if isinstance(service, dict):
                            car_details = service.get('car_details', service.get('details', car_details))
                            if car_details:
                                break

            # Try to get location from other possible fields
            if not location:
                location = getattr(booking, 'location', '') or ""
                if not location and hasattr(booking, 'address'):
                    location = getattr(booking, 'address', '') or ""

            # Calculate deadline and time remaining from the assignment for this washer
            deadline = None
            time_remaining_minutes = None
            estimated_duration_minutes = None
            # Find this washer's assignment for this booking
            washer_assignment = next((a for a in all_assignments if a.washer_id == current_user.id), None)
            if washer_assignment and washer_assignment.estimated_duration_minutes and washer_assignment.assigned_at:
                estimated_duration_minutes = washer_assignment.estimated_duration_minutes
                deadline = washer_assignment.assigned_at + timedelta(minutes=estimated_duration_minutes)
                # Calculate time remaining until deadline
                now = datetime.utcnow()
                if now < deadline:
                    time_remaining = deadline - now
                    time_remaining_minutes = int(time_remaining.total_seconds() / 60)
                else:
                    time_remaining_minutes = 0  # Deadline passed

            booking_dict = BookingRead(
                id=booking.id,
                customer_id=booking.customer_id,
                customer_name=customer_name,
                car_details=car_details,
                service_type=booking.service_type,
                vehicle_type=booking.vehicle_type,
                status=booking.status,
                booking_date=booking.booking_date,
                assigned_at=booking.assigned_at,
                accepted_at=booking.accepted_at,
                completed_at=booking.completed_at,
                total_amount=booking.total_amount,
                created_at=booking.created_at,
                updated_at=booking.updated_at
            )

            # Add the additional fields
            booking_dict_dict = booking_dict.dict()
            booking_dict_dict['booking_time'] = booking_time
            booking_dict_dict['location'] = location
            booking_dict_dict['selected_services_text'] = selected_services_text
            booking_dict_dict['customer_phone'] = customer_phone
            booking_dict_dict['assigned_washers'] = assigned_washer_ids
            booking_dict_dict['required_washers'] = total_required
            booking_dict_dict['assignment_status'] = {
                'confirmed_washers': confirmed_washer_ids,
                'total_required': total_required,
                'confirmed_count': confirmed_count,
                'is_fully_confirmed': confirmed_count >= total_required
            }
            # Add deadline and time remaining for time tracking
            booking_dict_dict['deadline'] = deadline.isoformat() if deadline else None
            booking_dict_dict['time_remaining_minutes'] = time_remaining_minutes
            booking_dict_dict['estimated_duration_minutes'] = estimated_duration_minutes

            bookings_data.append(booking_dict_dict)

        return {
            "status": "success",
            "data": bookings_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get bookings: {str(e)}")


@router.put("/washer/bookings/{booking_id}/status")
async def update_booking_status(
    booking_id: str,
    status_update: dict,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update the status of a booking assigned to the current washer.
    When a washer accepts, it updates their assignment, not the booking itself.
    The booking status will automatically become ACCEPTED when all required washers have accepted.
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Convert string ID to UUID
        try:
            booking_uuid = uuid.UUID(booking_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid booking ID format")

        # Get the booking WITH assignments joined to avoid N+1 queries
        from sqlmodel import select
        from ...models.auth_models import Booking, BookingStatus, User
        from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus

        booking = session.get(Booking, booking_uuid)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Pre-fetch assignments for this booking in a single query
        assignments_query = select(BookingAssignment).where(
            BookingAssignment.booking_id == booking.id
        )
        all_assignments = session.exec(assignments_query).all()

        # Find the assignment for THIS washer
        assignment = next((a for a in all_assignments if a.washer_id == current_user.id), None)

        if not assignment:
            raise HTTPException(status_code=403, detail="Access denied: This booking is not assigned to you")

        # Validate the status from the request body
        if "status" not in status_update:
            raise HTTPException(status_code=400, detail="Status is required")

        new_status_str = status_update["status"]

        # For now, handle ACCEPTED by updating assignment status to CONFIRMED (accepted by washer)
        # In future, could support other statuses
        if new_status_str == "ACCEPTED":
            # Update assignment as accepted by the washer
            assignment.status = BookingAssignmentStatus.CONFIRMED
            assignment.updated_at = datetime.utcnow()
            session.add(assignment)

            # Count confirmed assignments from pre-fetched list
            confirmed_count = sum(1 for a in all_assignments if a.status == BookingAssignmentStatus.CONFIRMED)
            required_washers = booking.team_size or 1

            # Update booking status based on confirmation progress
            if confirmed_count >= required_washers:
                booking.status = BookingStatus.TEAM_FORMED
                booking.accepted_at = datetime.utcnow()
            else:
                booking.status = BookingStatus.ACCEPTED

            booking.updated_at = datetime.utcnow()
            session.add(booking)

            # Commit both assignment and booking together (single transaction)
            session.commit()

            # Broadcast asynchronously (don't await to avoid blocking response)
            if booking.status in [BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS, BookingStatus.COMPLETED, BookingStatus.TEAM_FORMED]:
                try:
                    from .admin_washers_tracking import broadcast_status_update
                    # Fire and forget - don't await
                    asyncio.create_task(broadcast_status_update(str(booking.id), str(current_user.id), booking.status.value, session))
                except Exception as e:
                    logger.warning(f"Could not broadcast status update: {e}")

            # Update washer location in background (don't block response)
            if booking.latitude and booking.longitude:
                try:
                    washer = session.get(User, current_user.id)
                    if washer:
                        washer.latitude = booking.latitude
                        washer.longitude = booking.longitude
                        washer.updated_at = datetime.utcnow()
                        session.add(washer)
                        session.commit()
                except Exception as e:
                    logger.warning(f"Failed to update washer location: {str(e)}")

            # Return updated booking WITHOUT calling the expensive helper
            # Just return minimal data needed by frontend
            return {
                "status": "success",
                "message": "Booking accepted successfully",
                "booking": {
                    "id": str(booking.id),
                    "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                    "assigned_at": booking.assigned_at.isoformat() if booking.assigned_at else None,
                    "accepted_at": booking.accepted_at.isoformat() if booking.accepted_at else None,
                    "completed_at": booking.completed_at.isoformat() if booking.completed_at else None,
                    "updated_at": booking.updated_at.isoformat() if booking.updated_at else None,
                }
            }
        else:
            # For other status transitions (ON_THE_WAY, IN_PROGRESS, COMPLETED)
            try:
                new_status = BookingStatus(new_status_str)
            except ValueError:
                valid_statuses = [status.value for status in BookingStatus]
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid status. Valid statuses are: {valid_statuses}"
                )

            current_status = booking.status
            valid_transitions = {
                BookingStatus.PENDING: [BookingStatus.CANCELLED],
                BookingStatus.ASSIGNED: [BookingStatus.CANCELLED],
                BookingStatus.TEAM_FORMED: [BookingStatus.ON_THE_WAY, BookingStatus.CANCELLED],
                BookingStatus.ACCEPTED: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
                BookingStatus.ON_THE_WAY: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
                BookingStatus.IN_PROGRESS: [BookingStatus.COMPLETED, BookingStatus.CANCELLED],
                BookingStatus.COMPLETED: [],
                BookingStatus.CANCELLED: []
            }

            if new_status not in valid_transitions.get(current_status, []):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid status transition: {current_status.value} -> {new_status.value}"
                )

            # Update booking status
            booking.status = new_status

            # Set timestamps
            if new_status == BookingStatus.ON_THE_WAY:
                booking.assigned_at = booking.assigned_at or datetime.utcnow()
            elif new_status == BookingStatus.IN_PROGRESS:
                booking.assigned_at = booking.assigned_at or datetime.utcnow()
                booking.accepted_at = booking.accepted_at or datetime.utcnow()
            elif new_status == BookingStatus.COMPLETED:
                booking.completed_at = datetime.utcnow()

            booking.updated_at = datetime.utcnow()
            session.add(booking)

            # Update assignment status if needed (using pre-fetched assignment)
            if new_status in [BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS, BookingStatus.COMPLETED] and assignment:
                if new_status == BookingStatus.ON_THE_WAY:
                    assignment.status = BookingAssignmentStatus.ON_THE_WAY
                    assignment.started_at = datetime.utcnow()  # Set timer start when washer begins
                elif new_status == BookingStatus.IN_PROGRESS:
                    assignment.status = BookingAssignmentStatus.IN_PROGRESS
                elif new_status == BookingStatus.COMPLETED:
                    assignment.status = BookingAssignmentStatus.COMPLETED
                assignment.updated_at = datetime.utcnow()
                session.add(assignment)

            # Update washer location if needed
            if new_status in [BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS, BookingStatus.COMPLETED]:
                if booking.latitude and booking.longitude:
                    washer = session.get(User, current_user.id)
                    if washer and (washer.latitude != booking.latitude or washer.longitude != booking.longitude):
                        washer.latitude = booking.latitude
                        washer.longitude = booking.longitude
                        washer.updated_at = datetime.utcnow()
                        session.add(washer)

            # Single commit for all changes
            session.commit()

            # Broadcast asynchronously (don't await)
            if booking.status in [BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS, BookingStatus.COMPLETED]:
                try:
                    from .admin_washers_tracking import broadcast_status_update
                    asyncio.create_task(broadcast_status_update(str(booking.id), str(current_user.id), booking.status.value, session))
                except Exception as e:
                    logger.warning(f"Could not broadcast status update: {e}")

            # Return minimal booking data (no expensive helper call)
            return {
                "status": "success",
                "message": f"Booking status updated to {new_status.value}",
                "booking": {
                    "id": str(booking.id),
                    "status": booking.status.value,
                    "assigned_at": booking.assigned_at.isoformat() if booking.assigned_at else None,
                    "accepted_at": booking.accepted_at.isoformat() if booking.accepted_at else None,
                    "completed_at": booking.completed_at.isoformat() if booking.completed_at else None,
                    "updated_at": booking.updated_at.isoformat() if booking.updated_at else None,
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        logger.error(f"Failed to update booking status: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update booking status: {str(e)}")


# Helper function to format booking response
async def get_washer_bookings_from_booking(
    booking: Booking,
    washer_id: uuid.UUID,
    session: Session
):
    """Helper to format booking response with washer-specific data"""
    # Get all assignments for this booking
    assignment_query = select(BookingAssignment).where(
        BookingAssignment.booking_id == booking.id
    )
    assignments = session.exec(assignment_query).all()
    assigned_washer_ids = [str(assignment.washer_id) for assignment in assignments]
    confirmed_washer_ids = [
        str(assignment.washer_id) for assignment in assignments
        if assignment.status == BookingAssignmentStatus.CONFIRMED
    ]

    # Safely get customer name and phone
    customer_name = "Unknown Customer"
    customer_phone = ""
    location = ""
    selected_services_text = ""

    if hasattr(booking, 'customer') and booking.customer:
        customer_name = getattr(booking.customer, 'full_name', 'Unknown Customer')
        customer_phone = getattr(booking.customer, 'phone_number', '')

        # Try to get address/location from customer if available
        customer_address = getattr(booking.customer, 'address', None)
        if customer_address:
            location = f"{customer_address}"

    # Extract booking time from booking_date
    booking_time = booking.booking_date.strftime("%H:%M") if booking.booking_date else None

    # Extract car details and selected services from selected_services if available
    car_details = ""
    if hasattr(booking, 'selected_services') and booking.selected_services:
        services_list = booking.selected_services if isinstance(booking.selected_services, list) else []

        # Build a string of selected services for display
        service_names = []
        for service in services_list:
            if isinstance(service, dict):
                # Get service names for display
                service_name = service.get('name', service.get('service_name', ''))
                if service_name:
                    service_names.append(service_name)

                # Also look for car details
                car_details = service.get('details', service.get('car_details', car_details))

        if service_names:
            selected_services_text = ", ".join(service_names)

        # If we still don't have car_details, look for it in other common keys
        if not car_details:
            for service in services_list:
                if isinstance(service, dict):
                    car_details = service.get('car_details', service.get('details', car_details))
                    if car_details:
                        break

    # Try to get location from other possible fields
    if not location:
        location = getattr(booking, 'location', '') or ""
        if not location and hasattr(booking, 'address'):
            location = getattr(booking, 'address', '') or ""

    booking_response = BookingRead(
        id=booking.id,
        customer_id=booking.customer_id,
        customer_name=customer_name,
        car_details=car_details,
        service_type=booking.service_type,
        vehicle_type=booking.vehicle_type,
        status=booking.status,
        booking_date=booking.booking_date,
        assigned_at=booking.assigned_at,
        accepted_at=booking.accepted_at,
        completed_at=booking.completed_at,
        total_amount=booking.total_amount,
        created_at=booking.created_at,
        updated_at=booking.updated_at
    )

    # Add the additional fields that the frontend expects
    booking_response_dict = booking_response.dict()
    booking_response_dict['booking_time'] = booking_time
    booking_response_dict['location'] = location
    booking_response_dict['selected_services_text'] = selected_services_text
    booking_response_dict['customer_phone'] = customer_phone
    booking_response_dict['assigned_washers'] = assigned_washer_ids
    booking_response_dict['required_washers'] = booking.team_size or 1
    booking_response_dict['assignment_status'] = {
        'confirmed_washers': confirmed_washer_ids,
        'total_required': booking.team_size or 1,
        'confirmed_count': len(confirmed_washer_ids),
        'is_fully_confirmed': len(confirmed_washer_ids) >= (booking.team_size or 1)
    }

    return {
        "status": "success",
        "data": booking_response_dict
    }


@router.get("/washer/earnings")
async def get_washer_earnings(
    period: Optional[str] = "monthly",
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get earnings data for the current washer
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        washer_service = WasherService(session)
        earnings_data = washer_service.get_earnings(
            washer_id=current_user.id,
            period=period,
            start_date=start_date,
            end_date=end_date
        )

        return {
            "status": "success",
            "data": earnings_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get earnings: {str(e)}")


@router.get("/washer/profile")
async def get_washer_profile(
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get profile information for the current washer
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Get the washer's profile from the database
        washer = session.get(User, current_user.id)
        if not washer:
            raise HTTPException(status_code=404, detail="Washer not found")

        # For now, return the user data we have
        profile_data = {
            "id": washer.id,
            "full_name": washer.full_name,
            "email": washer.email,
            "phone_number": washer.phone_number,
            "cnic_id": washer.cnic_id,
            "profile_picture": washer.profile_picture if hasattr(washer, 'profile_picture') else None,
            "service_area": washer.service_area,
            "latitude": washer.latitude,
            "longitude": washer.longitude,
            "created_at": washer.created_at,
            "updated_at": washer.updated_at
        }

        # Add vehicle details if available
        if hasattr(washer, 'vehicle_details') and washer.vehicle_details:
            profile_data["vehicle_details"] = washer.vehicle_details
        else:
            profile_data["vehicle_details"] = {
                "vehicle_type": "Not specified",
                "vehicle_model": "Not specified",
                "equipment": [],
                "license_plate": "Not specified"
            }

        return {
            "status": "success",
            "data": profile_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get profile: {str(e)}")


@router.post("/washer/profile/upload-picture")
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Upload a profile picture for the current washer
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Validate file type
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
        file_ext = Path(file.filename).suffix.lower() if file.filename else ''
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Invalid file type. Only JPG, PNG, GIF, and WebP are allowed.")

        # Create unique filename
        unique_id = uuid.uuid4().hex[:8]
        filename = f"{current_user.id}_{unique_id}{file_ext}"
        upload_dir = Path("uploads/profile_pictures")
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / filename

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Get the URL (served via static files mount)
        base_url = "http://localhost:8000"  # Adjust for production
        profile_picture_url = f"{base_url}/uploads/profile_pictures/{filename}"

        # Update user's profile_picture field
        washer = session.get(User, current_user.id)
        if not washer:
            raise HTTPException(status_code=404, detail="Washer not found")

        washer.profile_picture = profile_picture_url
        washer.updated_at = datetime.utcnow()
        session.add(washer)
        session.commit()
        session.refresh(washer)

        return {
            "status": "success",
            "data": {
                "profile_picture": profile_picture_url,
                "message": "Profile picture uploaded successfully"
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading profile picture: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to upload profile picture: {str(e)}")


@router.put("/washer/profile")
async def update_washer_profile(
    profile_update: dict,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update profile information for the current washer
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Get the washer from the database
        washer = session.get(User, current_user.id)
        if not washer:
            raise HTTPException(status_code=404, detail="Washer not found")

        # Update allowed fields
        allowed_fields = {"full_name", "phone_number", "service_area", "latitude", "longitude", "profile_picture"}

        # Check if we need to geocode service_area
        geocoding_service = GeocodingService()
        service_area_to_geocode = profile_update.get("service_area")

        for field, value in profile_update.items():
            if field in allowed_fields:
                setattr(washer, field, value)

        # If service_area is being updated and coordinates are not provided, try to geocode
        if service_area_to_geocode and ("latitude" not in profile_update or "longitude" not in profile_update):
            try:
                coords = await geocoding_service.geocode_address(service_area_to_geocode)
                if coords:
                    washer.latitude = coords[0]
                    washer.longitude = coords[1]
                    logger.info(f"Successfully geocoded washer service area: {service_area_to_geocode} -> ({coords[0]}, {coords[1]})")
                else:
                    logger.warning(f"Could not geocode washer service area: {service_area_to_geocode}")
            except Exception as e:
                logger.warning(f"Geocoding error for washer service area '{service_area_to_geocode}': {str(e)}")

        # Handle vehicle details separately if provided
        if "vehicle_details" in profile_update:
            # For now, we'll just store as JSON, assuming the User model supports it
            if hasattr(washer, 'vehicle_details'):
                washer.vehicle_details = profile_update["vehicle_details"]

        washer.updated_at = datetime.utcnow()

        session.add(washer)
        session.commit()
        session.refresh(washer)

        # Broadcast location update to admin tracking (if location was updated)
        if profile_update.get('latitude') or profile_update.get('longitude'):
            try:
                from .admin_washers_tracking import broadcast_location_update
                await broadcast_location_update(str(washer.id), session)
            except Exception as e:
                logger.warning(f"Could not broadcast location update: {e}")

        # Return updated profile
        profile_data = {
            "id": washer.id,
            "full_name": washer.full_name,
            "email": washer.email,
            "phone_number": washer.phone_number,
            "cnic_id": washer.cnic_id,
            "profile_picture": washer.profile_picture if hasattr(washer, 'profile_picture') else None,
            "service_area": washer.service_area,
            "latitude": washer.latitude,
            "longitude": washer.longitude,
            "created_at": washer.created_at,
            "updated_at": washer.updated_at
        }

        # Add vehicle details if available
        if hasattr(washer, 'vehicle_details') and washer.vehicle_details:
            profile_data["vehicle_details"] = washer.vehicle_details

        return {
            "status": "success",
            "data": profile_data
        }
    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")


@router.put("/washer/availability")
async def update_washer_availability(
    availability_update: dict,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update the availability status of the current washer
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Validate required fields
        if "is_online" not in availability_update:
            raise HTTPException(status_code=400, detail="is_online is required")

        is_online = availability_update["is_online"]
        reason = availability_update.get("reason")

        if not isinstance(is_online, bool):
            raise HTTPException(status_code=400, detail="is_online must be a boolean")

        # Get the washer user from database
        from ...models.auth_models import User
        washer = session.get(User, current_user.id)
        if not washer:
            raise HTTPException(status_code=404, detail="Washer not found")

        # Update the is_online status in the database
        washer.is_online = is_online
        washer.updated_at = datetime.utcnow()
        session.add(washer)
        session.commit()
        session.refresh(washer)

        availability_data = {
            "is_online": is_online,
            "last_updated": washer.updated_at.isoformat(),
            "reason": reason
        }

        return {
            "status": "success",
            "data": availability_data
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        logger.error(f"Error updating availability for user {current_user.id}: {str(e)}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to update availability: {str(e)}")


@router.post("/washer/bookings/{booking_id}/join")
async def join_booking(
    booking_id: str,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Join a booking as a washer - DISABLED: Only admins can assign jobs now
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    # Restrict self-assignment - only allow if the booking was assigned by admin
    raise HTTPException(
        status_code=403,
        detail="Self-assignment is disabled. Only admin can assign jobs to washers."
    )


@router.post("/washer/bookings/{booking_id}/leave")
async def leave_booking(
    booking_id: str,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Leave a booking as a washer - DISABLED: Only admins can unassign jobs now
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    # Restrict self-unassignment - only admin can unassign jobs
    raise HTTPException(
        status_code=403,
        detail="Self-unassignment is disabled. Only admin can unassign jobs from washers."
    )


class LocationUpdate(BaseModel):
    """Request model for washer location updates"""
    latitude: float
    longitude: float


@router.post("/washer/location/update")
async def update_washer_location(
    location_update: LocationUpdate,
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update the current washer's GPS location.
    Used for real-time tracking when washer is en route to a booking.
    """
    # Verify user is a washer
    if current_user.role != UserRole.WASHER:
        raise HTTPException(status_code=403, detail="Access denied: Washers only")

    try:
        # Validate coordinates are within valid ranges
        if not (-90 <= location_update.latitude <= 90):
            raise HTTPException(status_code=400, detail="Invalid latitude: must be between -90 and 90")

        if not (-180 <= location_update.longitude <= 180):
            raise HTTPException(status_code=400, detail="Invalid longitude: must be between -180 and 180")

        # Get the washer from database
        washer = session.get(User, current_user.id)
        if not washer:
            raise HTTPException(status_code=404, detail="Washer not found")

        # Update location
        washer.latitude = location_update.latitude
        washer.longitude = location_update.longitude
        washer.updated_at = datetime.utcnow()

        session.add(washer)
        session.commit()
        session.refresh(washer)

        return {
            "status": "success",
            "data": {
                "latitude": washer.latitude,
                "longitude": washer.longitude,
                "updated_at": washer.updated_at.isoformat()
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating washer location: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update location: {str(e)}")


@router.websocket("/ws/washer")
async def washer_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for washers to receive real-time updates.
    Sends notifications for new assignments, status changes, etc.
    Washers can also send location updates through this connection.
    """
    try:
        # Authenticate via query parameter (token)
        token = websocket.query_params.get('token')
        if not token:
            await websocket.close(code=4001, reason='Missing authentication token')
            return

        # Decode token to get user ID
        try:
            payload = decode_jwt_token(token)
            user_id = payload.get('sub')
            if not user_id:
                await websocket.close(code=4002, reason='Invalid token')
                return
        except Exception as e:
            logger.error(f"WebSocket auth error: {e}")
            await websocket.close(code=4002, reason='Invalid token')
            return

        await washer_manager.connect(websocket, user_id)
        logger.info(f"[DEBUG] Washer connected, user_id={user_id}")

        # Send initial connection success
        await websocket.send_json({
            "type": "connected",
            "message": "WebSocket connected successfully",
            "user_id": user_id
        })
        logger.info(f"[DEBUG] Initial connected message sent")

        # Handle incoming messages (location updates, etc.)
        logger.info(f"[DEBUG] Entering receive loop for washer {user_id}")
        while True:
            logger.debug(f"[DEBUG] Waiting for message from washer {user_id}...")
            data = await websocket.receive_text()
            logger.info(f"[DEBUG] Received raw data: {data[:200]}")
            try:
                logger.info(f"[DEBUG] Parsing as JSON...")
                message = json.loads(data)

                # Handle location update from washer
                if message.get('type') == 'location_update':
                    logger.info(f"[DEBUG] Received location_update message")
                    latitude = message.get('latitude')
                    longitude = message.get('longitude')
                    logger.info(f"[DEBUG] Extracted coordinates: lat={latitude}, lon={longitude}")

                    if latitude and longitude:
                        logger.info(f"[DEBUG] Coordinates valid, updating database...")
                        # Update washer's location in database
                        gen = get_session()
                        session = next(gen)
                        try:
                            washer = session.get(User, uuid.UUID(user_id))
                            if washer:
                                washer.latitude = latitude
                                washer.longitude = longitude
                                washer.updated_at = datetime.utcnow()
                                session.add(washer)
                                session.commit()
                                session.refresh(washer)
                                logger.info(f"[DEBUG] Database updated with new location: ({washer.latitude}, {washer.longitude})")

                                # Broadcast to admin tracking
                                try:
                                    from .admin_washers_tracking import broadcast_location_update
                                    await broadcast_location_update(user_id, session)
                                    logger.info(f"[DEBUG] Broadcast sent to admin tracking")
                                except Exception as e:
                                    logger.warning(f"Could not broadcast location to admin: {e}")
                        finally:
                            session.close()

                # Handle ping
                elif data == "ping":
                    await websocket.send_json({"type": "pong"})

            except json.JSONDecodeError:
                # Not JSON, treat as ping
                if data == "ping":
                    await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        if 'user_id' in locals():
            washer_manager.disconnect(user_id)
    except Exception as e:
        logger.error(f"Washer WebSocket error: {e}")
        if 'user_id' in locals():
            washer_manager.disconnect(user_id)


async def broadcast_assignment_to_washer(washer_id: str, booking_data: dict, session: Session = None):
    """
    Broadcast new assignment to a washer via WebSocket.
    Called when admin assigns a booking to a washer.
    """
    try:
        await washer_manager.send_to_washer(washer_id, {
            "type": "new_assignment",
            "data": booking_data,
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"Broadcasted new assignment to washer {washer_id}")
    except Exception as e:
        logger.error(f"Error broadcasting assignment to washer {washer_id}: {e}")


async def broadcast_washer_status_change(washer_id: str, booking_id: str, status: str, session: Session = None):
    """
    Broadcast status change to a washer via WebSocket.
    Called when booking status changes (e.g., assigned, accepted, team_formed, etc.)
    """
    try:
        await washer_manager.send_to_washer(washer_id, {
            "type": "status_change",
            "booking_id": booking_id,
            "status": status,
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"Broadcasted status change to washer {washer_id}: booking {booking_id} -> {status}")
    except Exception as e:
        logger.error(f"Error broadcasting status change to washer {washer_id}: {e}")
