from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from sqlmodel import Session, select
from ...database import get_session
from ...models.auth_models import Booking, BookingCreate, BookingRead, BookingStatus, User, UserRead, UserRole, VehicleType
from ...models.booking_assignment import BookingAssignment
from datetime import datetime, timedelta
from sqlalchemy import func
from pydantic import BaseModel
import uuid
from .auth import get_current_user

# Define request model for creating a booking
class CreateBookingRequest(BaseModel):
    customer_id: uuid.UUID
    team_size: Optional[int] = 1  # Size of the team requested, defaults to 1
    service_type: str
    vehicle_type: str
    booking_date: str
    booking_time: str
    location: str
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
        )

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


@router.get("/admin/bookings")
async def get_all_bookings(session: Session = Depends(get_session)):
    """
    Get all bookings for admin dashboard
    """
    try:
        bookings = session.exec(select(Booking)).all()
        return {
            "status": "success",
            "data": [BookingRead.from_orm(booking) for booking in bookings]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.get("/admin/bookings/{status}")
async def get_bookings_by_status(status: str, session: Session = Depends(get_session)):
    """
    Get bookings by status for admin dashboard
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

        return {
            "status": "success",
            "data": [BookingRead.from_orm(booking) for booking in bookings]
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

        session.add(booking)
        session.commit()
        session.refresh(booking)

        booking_dict = BookingRead(
            id=booking.id,
            customer_id=booking.customer_id,
            washer_id=booking.washer_id,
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

        # Get bookings where washer is assigned or status is open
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

            booking_dict = {
                "id": booking.id,
                "customer_id": booking.customer_id,
                "customer_name": booking.customer.full_name,
                "customer_phone": booking.customer.phone_number,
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