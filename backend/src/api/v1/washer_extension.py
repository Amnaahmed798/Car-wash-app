"""
Washer Extension Request and Assignment APIs
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlmodel import Session, select
import uuid
from datetime import datetime, timedelta

from ...database import get_session
from ...models.auth_models import User, Booking
from ...models.booking_assignment import BookingAssignment
from ...models.extension_request import ExtensionRequest, ExtensionRequestStatus
from ...auth.jwt import get_current_user

router = APIRouter()

@router.get("/washer/assignments/me")
async def get_my_assignments(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get current washer's assignments with deadline and extension info
    """
    if current_user.role != "WASHER":
        raise HTTPException(status_code=403, detail="Only washers can access this endpoint")

    # Get assignments for this washer (all statuses)
    assignments = session.exec(
        select(BookingAssignment).where(BookingAssignment.washer_id == current_user.id)
    ).all()

    result = []
    for assignment in assignments:
        booking = session.get(Booking, assignment.booking_id)
        if not booking:
            continue

        # Get any pending extension requests for this assignment
        extension_request = session.exec(
            select(ExtensionRequest)
            .where(ExtensionRequest.booking_id == assignment.booking_id)
            .where(ExtensionRequest.washer_id == current_user.id)
            .where(ExtensionRequest.status == ExtensionRequestStatus.PENDING)
        ).first()

        # Format selected services as readable text
        selected_services_text = None
        if booking.selected_services and isinstance(booking.selected_services, list):
            service_names = [service.get('name', 'Unknown') for service in booking.selected_services]
            selected_services_text = ', '.join(service_names)

        # Calculate deadline
        deadline = None
        time_remaining_minutes = None
        if assignment.assigned_at:
            # Base deadline from assigned_at + estimated duration
            base_duration = assignment.estimated_duration_minutes or 60  # Default 1 hour
            deadline = assignment.assigned_at + timedelta(minutes=base_duration)

            # If extended minutes exist, add them
            if assignment.extended_minutes:
                deadline = deadline + timedelta(minutes=assignment.extended_minutes)

            # Calculate time remaining
            now = datetime.utcnow()
            if now < deadline:
                time_remaining = deadline - now
                time_remaining_minutes = int(time_remaining.total_seconds() / 60)
            else:
                time_remaining_minutes = 0

        result.append({
            "assignment_id": str(assignment.id),
            "booking_id": str(assignment.booking_id),
            "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
            "assigned_at": assignment.assigned_at.isoformat() if assignment.assigned_at else None,
            "estimated_duration_minutes": assignment.estimated_duration_minutes,
            "extended_minutes": assignment.extended_minutes,
            "deadline": deadline.isoformat() if deadline else None,
            "time_remaining_minutes": time_remaining_minutes,
            "has_pending_extension": extension_request is not None,
            "booking": {
                "id": str(booking.id),
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type,
                "location": booking.location,
                "latitude": booking.latitude,
                "longitude": booking.longitude,
                "booking_date": booking.booking_date.isoformat() if booking.booking_date else None,
                "total_amount": booking.total_amount,
                "team_size": booking.team_size,
                # Include booking status
                "status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                # Include customer information
                "customer_name": booking.customer.full_name if booking.customer else None,
                "customer_phone": booking.customer.phone_number if booking.customer else None,
                # Include service details
                "selected_services": booking.selected_services,
                "selected_services_text": selected_services_text,
                # Include booking time
                "booking_time": booking.booking_date.strftime('%I:%M %p') if booking.booking_date else None,
                # Additional fields for completeness
                "created_at": booking.created_at.isoformat() if booking.created_at else None,
                "updated_at": booking.updated_at.isoformat() if booking.updated_at else None,
                "accepted_at": booking.accepted_at.isoformat() if booking.accepted_at else None,
                "completed_at": booking.completed_at.isoformat() if booking.completed_at else None
            }
        })

    return {"status": "success", "data": result}

@router.post("/washer/extension-request")
async def request_extension(
    request_data: dict,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Washer requests time extension for a booking
    """
    try:
        booking_id = request_data.get('booking_id')
        requested_minutes = request_data.get('requested_minutes')
        reason = request_data.get('reason', '')

        # Validation
        if not booking_id or not requested_minutes:
            raise HTTPException(status_code=400, detail="booking_id and requested_minutes are required")

        if not isinstance(requested_minutes, int) or requested_minutes <= 0:
            raise HTTPException(status_code=400, detail="requested_minutes must be a positive integer")

        if requested_minutes > 180:  # Max 3 hours
            raise HTTPException(status_code=400, detail="Cannot request more than 180 minutes (3 hours)")

        # Check if booking exists and user is assigned
        assignment = session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.booking_id == uuid.UUID(booking_id))
            .where(BookingAssignment.washer_id == current_user.id)
        ).first()

        if not assignment:
            raise HTTPException(status_code=404, detail="No assignment found for this booking")

        # Check if assignment is in a valid status
        valid_statuses = ['CONFIRMED', 'IN_PROGRESS', 'ON_THE_WAY', 'TEAM_FORMED']
        if assignment.status.value not in valid_statuses:
            raise HTTPException(status_code=400, detail="Cannot request extension for current assignment status")

        # Check if there's already a pending request
        existing_request = session.exec(
            select(ExtensionRequest)
            .where(ExtensionRequest.booking_id == uuid.UUID(booking_id))
            .where(ExtensionRequest.washer_id == current_user.id)
            .where(ExtensionRequest.status == ExtensionRequestStatus.PENDING)
        ).first()

        if existing_request:
            raise HTTPException(status_code=400, detail="An extension request is already pending for this booking")

        # Create extension request
        extension_request = ExtensionRequest(
            booking_id=uuid.UUID(booking_id),
            washer_id=current_user.id,
            requested_minutes=requested_minutes,
            reason=reason,
            status=ExtensionRequestStatus.PENDING,
            requested_at=datetime.utcnow()
        )
        session.add(extension_request)
        session.commit()
        session.refresh(extension_request)

        return {
            "status": "success",
            "message": "Extension request submitted successfully",
            "data": {
                "request_id": str(extension_request.id),
                "requested_minutes": extension_request.requested_minutes,
                "status": extension_request.status.value
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create extension request: {str(e)}")

@router.get("/washer/extension-requests/me")
async def get_my_extension_requests(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get washer's extension request history
    """
    try:
        requests = session.exec(
            select(ExtensionRequest)
            .where(ExtensionRequest.washer_id == current_user.id)
            .order_by(ExtensionRequest.requested_at.desc())
        ).all()

        result = []
        for req in requests:
            booking = session.get(Booking, req.booking_id)
            admin = session.get(User, req.admin_id) if req.admin_id else None

            result.append({
                "request_id": str(req.id),
                "booking_id": str(req.booking_id),
                "booking_service": booking.service_type if booking else "Unknown",
                "requested_minutes": req.requested_minutes,
                "reason": req.reason,
                "status": req.status.value if hasattr(req.status, 'value') else req.status,
                "admin_notes": req.admin_notes,
                "admin_name": admin.full_name if admin else None,
                "requested_at": req.requested_at.isoformat() if req.requested_at else None,
                "resolved_at": req.resolved_at.isoformat() if req.resolved_at else None
            })

        return {"status": "success", "data": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch extension requests: {str(e)}")
