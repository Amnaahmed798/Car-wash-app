from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List, Optional
from datetime import datetime, date
from sqlmodel import Session, select
from pydantic import BaseModel
import uuid
import logging
import os
import shutil
from pathlib import Path
from ...database import get_session
from ...models.auth_models import User, UserRead, UserRole
from ...models.auth_models import Booking, BookingStatus
from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from ...models.washer_models import BookingRead
from ...auth.jwt import get_current_user
from ...services.washer_service import WasherService
from ...services.geocoding_service import GeocodingService

logger = logging.getLogger(__name__)

router = APIRouter()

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

        # Get the booking
        booking = session.get(Booking, booking_uuid)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Find the assignment for this washer and booking
        assignment_query = select(BookingAssignment).where(
            BookingAssignment.booking_id == booking.id
        ).where(
            BookingAssignment.washer_id == current_user.id
        )
        assignment = session.exec(assignment_query).first()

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
            session.commit()
            session.refresh(assignment)

            # Check if all required washers have accepted (all assignments CONFIRMED)
            all_assignments_query = select(BookingAssignment).where(
                BookingAssignment.booking_id == booking.id
            )
            all_assignments = session.exec(all_assignments_query).all()

            # Count confirmed assignments
            confirmed_count = sum(1 for a in all_assignments if a.status == BookingAssignmentStatus.CONFIRMED)
            required_washers = booking.team_size or 1

            # Update booking status based on confirmation progress
            if confirmed_count >= required_washers:
                # All required washers have accepted -> TEAM_FORMED
                booking.status = BookingStatus.TEAM_FORMED
                booking.accepted_at = datetime.utcnow()  # Mark when team was fully formed
            else:
                # Some washers still need to accept -> ACCEPTED (partial acceptance)
                booking.status = BookingStatus.ACCEPTED
                # Don't set accepted_at yet - that's for when team is fully formed

            booking.updated_at = datetime.utcnow()
            session.add(booking)
            session.commit()
            session.refresh(booking)

            # Update washer's location to match the booking service location
            # This allows the map to show the washer at the job location
            try:
                washer = session.get(User, current_user.id)
                if washer and booking.latitude and booking.longitude:
                    washer.latitude = booking.latitude
                    washer.longitude = booking.longitude
                    washer.updated_at = datetime.utcnow()
                    session.add(washer)
                    session.commit()
                    session.refresh(washer)
            except Exception as e:
                logger.warning(f"Failed to update washer location: {str(e)}")
                # Don't fail the whole operation if location update fails
                pass

            # Return updated booking
            return await get_washer_bookings_from_booking(booking, current_user.id, session)
        else:
            # For other status transitions, allow direct booking update (ON_THE_WAY, etc.)
            # Validate status transition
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
                BookingStatus.ON_THE_WAY: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
                BookingStatus.ACCEPTED: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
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
            session.commit()
            session.refresh(booking)

            # For ON_THE_WAY status, also update washer location to booking location if not already set
            # (should already be set from ACCEPTED transition, but this ensures consistency)
            if new_status == BookingStatus.ON_THE_WAY:
                try:
                    washer = session.get(User, current_user.id)
                    if washer and booking.latitude and booking.longitude:
                        # Only update if coordinates differ
                        if washer.latitude != booking.latitude or washer.longitude != booking.longitude:
                            washer.latitude = booking.latitude
                            washer.longitude = booking.longitude
                            washer.updated_at = datetime.utcnow()
                            session.add(washer)
                            session.commit()
                            session.refresh(washer)
                except Exception as e:
                    logger.warning(f"Failed to update washer location: {str(e)}")
                    pass

            return await get_washer_bookings_from_booking(booking, current_user.id, session)

    except HTTPException:
        raise
    except Exception as e:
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

        # In this implementation, we'll just return the availability status
        # In a real system, you might want to store this in the database
        # or use a separate table to track washer availability

        availability_data = {
            "is_online": is_online,
            "last_updated": datetime.utcnow(),
            "reason": reason
        }

        return {
            "status": "success",
            "data": availability_data
        }
    except HTTPException:
        raise
    except Exception as e:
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