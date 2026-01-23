from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List
from sqlmodel import Session, select
from datetime import datetime, timedelta
from sqlalchemy import func
import os
import uuid
from ...database import get_session
from ...models.auth_models import (
    User, UserRead, Booking, BookingRead, BookingStatus, UserRole, UserStatus
)
from ...models.database_models import (
    Service, ServiceCreate, ServiceUpdate, ServiceRead, Media, MediaRead,
    Membership, MembershipCreate, MembershipUpdate, MembershipRead
)
from ...auth.jwt import get_current_admin_user, get_current_user

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_stats(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get dashboard statistics for admin panel
    """
    try:
        # Get user statistics
        users = session.exec(select(User)).all()
        total_users = len(users)

        # Count by role
        role_counts = {"CUSTOMER": 0, "WASHER": 0, "ADMIN": 0}
        for user in users:
            role_counts[user.role.value] = role_counts.get(user.role.value, 0) + 1

        # Get booking statistics
        bookings = session.exec(select(Booking)).all()
        total_bookings = len(bookings)

        # Count by status
        status_counts = {}
        active_services = 0
        pending_services = 0
        completed_jobs = 0

        for booking in bookings:
            status = booking.status.value
            status_counts[status] = status_counts.get(status, 0) + 1

            # Count completed jobs for today
            if (status == 'COMPLETED' and
                booking.completed_at and
                booking.completed_at.date() == datetime.utcnow().date()):
                completed_jobs += 1

        # Get revenue statistics
        total_revenue = sum(b.total_amount for b in bookings)

        # Get service statistics
        services = session.exec(select(Service)).all()
        for service in services:
            if service.is_active:
                active_services += 1
            else:
                pending_services += 1

        # Get booking trends (last 6 months)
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
                "total_users": total_users,
                "total_bookings": total_bookings,
                "total_revenue": total_revenue,
                "active_services": active_services,
                "pending_services": pending_services,
                "completed_jobs": completed_jobs,
                "role_counts": role_counts,
                "status_counts": status_counts,
                "analytics_data": analytics_data
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve dashboard stats: {str(e)}")


@router.get("/users")
async def get_users(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all users for admin management
    """
    try:
        users = session.exec(select(User)).all()
        users_data = []
        for user in users:
            user_dict = UserRead(
                id=str(user.id),  # Convert UUID to string for frontend
                email=user.email,
                full_name=user.full_name,
                role=user.role,
                status=user.status,
                email_verified=user.email_verified,
                phone_number=user.phone_number,
                cnic_id=user.cnic_id,
                service_area=user.service_area,
                vehicle_details=user.vehicle_details,
                created_at=user.created_at,
                updated_at=user.updated_at,
                last_login=user.last_login
            )
            users_data.append(user_dict)

        return {
            "status": "success",
            "data": users_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve users: {str(e)}")


@router.get("/users/{user_id}")
async def get_user_by_id(
    user_id: str,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific user by ID
    """
    try:
        # Convert string ID to UUID
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        user = session.get(User, user_uuid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user_dict = UserRead(
            id=str(user.id),  # Convert UUID to string for frontend
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            email_verified=user.email_verified,
            phone_number=user.phone_number,
            cnic_id=user.cnic_id,
            service_area=user.service_area,
            vehicle_details=user.vehicle_details,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login
        )

        return {
            "status": "success",
            "data": user_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve user: {str(e)}")


@router.post("/users")
async def create_user(
    user_data: dict,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Create a new user by admin
    """
    try:
        # Validate required fields
        required_fields = ["email", "full_name", "role"]
        for field in required_fields:
            if field not in user_data or not user_data[field]:
                raise HTTPException(status_code=400, detail=f"{field} is required")

        # Check if user with this email already exists
        existing_user = session.exec(
            select(User).where(User.email == user_data["email"])
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="User with this email already exists")

        # Validate role
        valid_roles = ["CUSTOMER", "WASHER", "ADMIN"]
        role = user_data["role"].upper()
        if role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role. Valid roles are: {valid_roles}")

        # Validate status if provided
        status = user_data.get("status", "ACTIVE").upper()
        valid_statuses = ["ACTIVE", "INACTIVE", "SUSPENDED"]
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Hash the password if provided
        password_hash = None
        if "password" in user_data and user_data["password"]:
            from ...auth.password import get_password_hash
            password_hash = get_password_hash(user_data["password"])

        # Import UserRole.Status for status
        from ...models.auth_models import UserRole

        # Create new user
        user = User(
            email=user_data["email"],
            full_name=user_data["full_name"],
            role=getattr(UserRole, role),
            status=getattr(UserStatus, status),  # Use UserStatus for status
            email_verified=user_data.get("email_verified", False),
            phone_number=user_data.get("phone_number"),
            cnic_id=user_data.get("cnic_id"),
            service_area=user_data.get("service_area"),
            vehicle_details=user_data.get("vehicle_details"),
            password_hash=password_hash  # Password hash can be None initially
        )

        session.add(user)
        session.commit()
        session.refresh(user)

        user_dict = UserRead(
            id=str(user.id),  # Convert UUID to string for frontend
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            email_verified=user.email_verified,
            phone_number=user.phone_number,
            cnic_id=user.cnic_id,
            service_area=user.service_area,
            vehicle_details=user.vehicle_details,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login
        )

        return {
            "status": "success",
            "data": user_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {str(e)}")


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    user_data: dict,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Update a user by admin
    """
    try:
        # Convert string ID to UUID
        user_uuid = uuid.UUID(user_id)
        user = session.get(User, user_uuid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Update fields if provided
        if "full_name" in user_data:
            user.full_name = user_data["full_name"]
        if "email" in user_data:
            # Check if email is already taken by another user
            existing_user = session.exec(
                select(User).where(User.email == user_data["email"]).where(User.id != user.id)
            ).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already in use by another user")
            user.email = user_data["email"]
        if "role" in user_data:
            valid_roles = ["CUSTOMER", "WASHER", "ADMIN"]
            role = user_data["role"].upper()
            if role in valid_roles:
                user.role = getattr(UserRole, role)
        if "status" in user_data:
            valid_statuses = ["ACTIVE", "INACTIVE", "SUSPENDED"]
            status = user_data["status"].upper()
            if status in valid_statuses:
                user.status = getattr(UserRole.Status, status)
        if "email_verified" in user_data:
            user.email_verified = user_data["email_verified"]
        if "phone_number" in user_data:
            user.phone_number = user_data["phone_number"]
        if "cnic_id" in user_data:
            user.cnic_id = user_data["cnic_id"]
        if "service_area" in user_data:
            user.service_area = user_data["service_area"]
        if "vehicle_details" in user_data:
            user.vehicle_details = user_data["vehicle_details"]

        # Update password if provided
        if "password" in user_data and user_data["password"]:
            from ...auth.password import get_password_hash
            user.password_hash = get_password_hash(user_data["password"])

        user.updated_at = datetime.utcnow()

        session.add(user)
        session.commit()
        session.refresh(user)

        user_dict = UserRead(
            id=str(user.id),  # Convert UUID to string for frontend
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            email_verified=user.email_verified,
            phone_number=user.phone_number,
            cnic_id=user.cnic_id,
            service_area=user.service_area,
            vehicle_details=user.vehicle_details,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login
        )

        return {
            "status": "success",
            "data": user_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update user: {str(e)}")


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Delete a user by admin
    """
    try:
        # Convert string ID to UUID
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        user = session.get(User, user_uuid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Don't allow deletion of own account
        if str(user.id) == str(current_user.id):  # Compare as strings to avoid UUID comparison issues
            raise HTTPException(status_code=400, detail="Cannot delete your own account")

        session.delete(user)
        session.commit()

        return {
            "status": "success",
            "message": "User deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete user: {str(e)}")


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: str,
    status_data: dict,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Update user status by admin
    """
    try:
        # The user_id from the frontend might be a string representation of the UUID
        # Convert string ID to UUID
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        user = session.get(User, user_uuid)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Validate status
        valid_statuses = ["ACTIVE", "INACTIVE", "SUSPENDED", "PENDING_APPROVAL", "APPROVED", "REJECTED", "BLOCKED", "ADMIN_ACTIVE"]
        new_status = status_data.get("status", "").upper()
        if new_status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Map status to appropriate UserStatus enum value based on user role
        try:
            if user.role == UserRole.CUSTOMER:
                if new_status == "ACTIVE":
                    user.status = UserStatus.ACTIVE
                elif new_status == "INACTIVE":
                    user.status = UserStatus.BLOCKED
                elif new_status == "SUSPENDED":
                    user.status = UserStatus.BLOCKED  # Map SUSPENDED to BLOCKED for customers
                elif new_status == "PENDING_APPROVAL":
                    user.status = UserStatus.BLOCKED  # Map to BLOCKED for customers
                elif new_status == "APPROVED":
                    user.status = UserStatus.ACTIVE  # Map to ACTIVE for customers
                elif new_status == "REJECTED":
                    user.status = UserStatus.BLOCKED
                else:
                    # Default to BLOCKED for unknown status for customers
                    user.status = UserStatus.BLOCKED
            elif user.role == UserRole.WASHER:
                if new_status == "ACTIVE":
                    user.status = UserStatus.APPROVED  # Map ACTIVE to APPROVED for washers
                elif new_status == "INACTIVE":
                    user.status = UserStatus.SUSPENDED  # Map INACTIVE to SUSPENDED for washers
                elif new_status == "SUSPENDED":
                    user.status = UserStatus.SUSPENDED
                elif new_status == "PENDING_APPROVAL":
                    user.status = UserStatus.PENDING_APPROVAL
                elif new_status == "APPROVED":
                    user.status = UserStatus.APPROVED
                elif new_status == "REJECTED":
                    user.status = UserStatus.REJECTED
                else:
                    # Default to SUSPENDED for unknown status for washers
                    user.status = UserStatus.SUSPENDED
            elif user.role == UserRole.ADMIN:
                if new_status == "ACTIVE":
                    user.status = UserStatus.ADMIN_ACTIVE  # Use ADMIN_ACTIVE for admin active status
                elif new_status == "INACTIVE":
                    user.status = UserStatus.BLOCKED
                elif new_status == "SUSPENDED":
                    user.status = UserStatus.BLOCKED  # Use BLOCKED for admin suspension
                elif new_status == "PENDING_APPROVAL":
                    user.status = UserStatus.BLOCKED
                elif new_status == "APPROVED":
                    user.status = UserStatus.ADMIN_ACTIVE
                elif new_status == "REJECTED":
                    user.status = UserStatus.BLOCKED
                else:
                    # Default to BLOCKED for unknown status for admins
                    user.status = UserStatus.BLOCKED
        except AttributeError as e:
            raise HTTPException(status_code=400, detail=f"Invalid status value for role {user.role}: {str(e)}")

        user.updated_at = datetime.utcnow()

        session.add(user)
        session.commit()
        session.refresh(user)

        user_dict = UserRead(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            status=user.status,
            email_verified=user.email_verified,
            phone_number=user.phone_number,
            cnic_id=user.cnic_id,
            service_area=user.service_area,
            vehicle_details=user.vehicle_details,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.last_login
        )

        return {
            "status": "success",
            "data": user_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update user status: {str(e)}")


@router.get("/bookings")
async def get_bookings(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all bookings for admin management
    """
    try:
        bookings = session.exec(select(Booking)).all()
        bookings_data = []
        for booking in bookings:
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
            bookings_data.append(booking_dict)

        return {
            "status": "success",
            "data": bookings_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings: {str(e)}")


@router.get("/bookings/{status}")
async def get_bookings_by_status(
    status: str,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get bookings by status for admin management
    """
    try:
        # Convert status to uppercase to match enum values
        status_upper = status.upper()

        # Handle both 'CANCELLED' and 'CANCELED' for compatibility
        if status_upper == 'CANCELED':
            status_upper = 'CANCELLED'

        # Validate status
        valid_statuses = ["PENDING", "ASSIGNED", "ACCEPTED", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
        if status_upper not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Query bookings with the specified status
        bookings = session.exec(
            select(Booking).where(Booking.status == BookingStatus[status_upper])
        ).all()

        bookings_data = []
        for booking in bookings:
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
            bookings_data.append(booking_dict)

        return {
            "status": "success",
            "data": bookings_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve bookings by status: {str(e)}")


@router.put("/bookings/{booking_id}/status")
async def update_booking_status(
    booking_id: str,
    status_data: dict,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Update booking status by admin
    """
    try:
        # Convert string ID to UUID
        booking_uuid = uuid.UUID(booking_id)
        booking = session.get(Booking, booking_uuid)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Validate status
        valid_statuses = ["PENDING", "ASSIGNED", "ACCEPTED", "IN_PROGRESS", "COMPLETED", "CANCELLED"]
        new_status = status_data.get("status", "").upper()

        # Handle both 'CANCELED' and 'CANCELLED' for compatibility
        if new_status == 'CANCELED':
            new_status = 'CANCELLED'

        if new_status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid statuses are: {valid_statuses}")

        # Update status
        booking.status = BookingStatus[new_status]
        booking.updated_at = datetime.utcnow()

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


@router.post("/services")
async def create_service(
    service_data: ServiceCreate,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Create a new service
    """
    try:
        # Check if service with this slug already exists
        existing_service = session.exec(
            select(Service).where(Service.slug == service_data.slug)
        ).first()

        if existing_service:
            raise HTTPException(status_code=400, detail="Service with this slug already exists")

        # Check if parent service exists if parent_service_id is provided
        if service_data.parent_service_id:
            parent_service = session.get(Service, service_data.parent_service_id)
            if not parent_service:
                raise HTTPException(status_code=404, detail="Parent service not found")

        service = Service(
            slug=service_data.slug,
            name=service_data.name,
            description=service_data.description,
            detailed_description=service_data.detailed_description,
            category=service_data.category,  # Use category instead of category_id
            icon=service_data.icon,
            image_path=service_data.image_path,
            is_active=service_data.is_active,
            parent_service_id=service_data.parent_service_id,
            service_type=service_data.service_type,
            sort_order=service_data.sort_order
        )

        session.add(service)
        session.commit()
        session.refresh(service)

        service_dict = ServiceRead(
            id=service.id,
            slug=service.slug,
            name=service.name,
            description=service.description,
            detailed_description=service.detailed_description,
            category=service.category,  # Use category instead of category_id
            icon=service.icon,
            image_path=service.image_path,
            is_active=service.is_active,
            parent_service_id=service.parent_service_id,
            service_type=service.service_type,
            sort_order=service.sort_order,
            created_at=service.created_at,
            updated_at=service.updated_at
        )

        return {
            "status": "success",
            "data": service_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create service: {str(e)}")


@router.put("/services/{service_id}")
async def update_service(
    service_id: int,
    service_data: ServiceUpdate,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing service
    """
    try:
        service = session.get(Service, service_id)
        if not service:
            raise HTTPException(status_code=404, detail="Service not found")

        # Check if parent service exists if parent_service_id is provided
        if service_data.parent_service_id is not None:
            if service_data.parent_service_id != service.id:  # Prevent circular reference
                parent_service = session.get(Service, service_data.parent_service_id)
                if not parent_service:
                    raise HTTPException(status_code=404, detail="Parent service not found")

        # Update fields if provided
        if service_data.name is not None:
            service.name = service_data.name
        if service_data.description is not None:
            service.description = service_data.description
        if service_data.category is not None:  # Use category instead of category_id
            service.category = service_data.category
        if service_data.icon is not None:
            service.icon = service_data.icon
        if service_data.image_path is not None:
            service.image_path = service_data.image_path
        if service_data.is_active is not None:
            service.is_active = service_data.is_active
        if service_data.parent_service_id is not None:
            service.parent_service_id = service_data.parent_service_id
        if service_data.service_type is not None:
            service.service_type = service_data.service_type
        if service_data.detailed_description is not None:
            service.detailed_description = service_data.detailed_description
        if service_data.sort_order is not None:
            service.sort_order = service_data.sort_order

        session.add(service)
        session.commit()
        session.refresh(service)

        service_dict = ServiceRead(
            id=service.id,
            slug=service.slug,
            name=service.name,
            description=service.description,
            detailed_description=service.detailed_description,
            category=service.category,  # Use category instead of category_id
            icon=service.icon,
            image_path=service.image_path,
            is_active=service.is_active,
            parent_service_id=service.parent_service_id,
            service_type=service.service_type,
            sort_order=service.sort_order,
            created_at=service.created_at,
            updated_at=service.updated_at
        )

        return {
            "status": "success",
            "data": service_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update service: {str(e)}")


@router.delete("/services/{service_id}")
async def delete_service(
    service_id: int,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Delete a service
    """
    try:
        service = session.get(Service, service_id)
        if not service:
            raise HTTPException(status_code=404, detail="Service not found")

        session.delete(service)
        session.commit()

        return {
            "status": "success",
            "message": "Service deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete service: {str(e)}")


@router.get("/services")
async def get_services(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all services with optional filtering by service type
    """
    try:
        services = session.exec(select(Service)).all()

        services_data = []
        for service in services:
            service_dict = ServiceRead(
                id=service.id,
                slug=service.slug,
                name=service.name,
                description=service.description,
                detailed_description=service.detailed_description,
                category=service.category,  # Use category instead of category_id
                icon=service.icon,
                image_path=service.image_path,
                is_active=service.is_active,
                parent_service_id=service.parent_service_id,
                service_type=service.service_type,
                sort_order=service.sort_order,
                created_at=service.created_at,
                updated_at=service.updated_at
            )
            services_data.append(service_dict)

        return {
            "status": "success",
            "data": services_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve services: {str(e)}")


@router.get("/services/hierarchy")
async def get_service_hierarchy(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get services in a hierarchical structure (main services with their sub-services)
    """
    try:
        services = session.exec(select(Service)).all()

        # Build a mapping of services by ID
        service_map = {service.id: service for service in services}

        # Build the hierarchy
        hierarchy = []
        for service in services:
            if service.service_type == "main_service":
                # This is a main service, find its children
                children = []
                for child_service in services:
                    if child_service.parent_service_id == service.id:
                        child_dict = ServiceRead(
                            id=child_service.id,
                            slug=child_service.slug,
                            name=child_service.name,
                            description=child_service.description,
                            detailed_description=child_service.detailed_description,
                            category=child_service.category,
                            icon=child_service.icon,
                            image_path=child_service.image_path,
                            is_active=child_service.is_active,
                            parent_service_id=child_service.parent_service_id,
                            service_type=child_service.service_type,
                            sort_order=child_service.sort_order,
                            created_at=child_service.created_at,
                            updated_at=child_service.updated_at
                        )
                        children.append(child_dict)

                # Sort children by sort_order
                children.sort(key=lambda x: x.sort_order)

                main_service_dict = ServiceRead(
                    id=service.id,
                    slug=service.slug,
                    name=service.name,
                    description=service.description,
                    detailed_description=service.detailed_description,
                    category=service.category,  # Use category instead of category_id
                    icon=service.icon,
                    image_path=service.image_path,
                    is_active=service.is_active,
                    parent_service_id=service.parent_service_id,
                    service_type=service.service_type,
                    sort_order=service.sort_order,
                    created_at=service.created_at,
                    updated_at=service.updated_at
                )

                hierarchy.append({
                    "main_service": main_service_dict,
                    "sub_services": children
                })

        return {
            "status": "success",
            "data": hierarchy
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve service hierarchy: {str(e)}")


@router.post("/media/upload")
async def upload_media(
    file: UploadFile = File(...),
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Upload media file
    """
    try:
        # Validate file type
        allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp", "application/pdf"]
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="File type not allowed")

        # Create uploads directory if it doesn't exist
        uploads_dir = "uploads"
        os.makedirs(uploads_dir, exist_ok=True)

        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(uploads_dir, unique_filename)

        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # Create media record in database
        media = Media(
            filename=unique_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=len(content),
            content_type=file.content_type,
            file_category=file.content_type.split('/')[0],  # image, application, etc.
            uploaded_by=current_user.id
        )

        session.add(media)
        session.commit()
        session.refresh(media)

        media_dict = MediaRead(
            id=media.id,
            filename=media.filename,
            original_filename=media.original_filename,
            file_path=media.file_path,
            file_size=media.file_size,
            content_type=media.content_type,
            file_category=media.file_category,
            uploaded_by=media.uploaded_by,
            created_at=media.created_at,
            updated_at=media.updated_at
        )

        return {
            "status": "success",
            "data": media_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload media: {str(e)}")


@router.get("/media")
async def get_media(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all media files
    """
    try:
        media_items = session.exec(select(Media)).all()
        media_data = []
        for media in media_items:
            media_dict = MediaRead(
                id=media.id,
                filename=media.filename,
                original_filename=media.original_filename,
                file_path=media.file_path,
                file_size=media.file_size,
                content_type=media.content_type,
                file_category=media.file_category,
                uploaded_by=media.uploaded_by,
                created_at=media.created_at,
                updated_at=media.updated_at
            )
            media_data.append(media_dict)

        return {
            "status": "success",
            "data": media_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve media: {str(e)}")


@router.delete("/media/{media_id}")
async def delete_media(
    media_id: int,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Delete a media file
    """
    try:
        media = session.get(Media, media_id)
        if not media:
            raise HTTPException(status_code=404, detail="Media not found")

        # Delete the actual file
        if os.path.exists(media.file_path):
            os.remove(media.file_path)

        session.delete(media)
        session.commit()

        return {
            "status": "success",
            "message": "Media deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete media: {str(e)}")


@router.get("/memberships")
async def get_memberships(
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Get all memberships for admin management
    """
    try:
        memberships = session.exec(select(Membership)).all()
        memberships_data = []
        for membership in memberships:
            membership_dict = MembershipRead(
                id=membership.id,
                name=membership.name,
                description=membership.description,
                discount_percentage=membership.discount_percentage,
                duration_months=membership.duration_months,
                created_at=membership.created_at,
                updated_at=membership.updated_at
            )
            memberships_data.append(membership_dict)

        return {
            "status": "success",
            "data": memberships_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memberships: {str(e)}")


@router.post("/memberships")
async def create_membership(
    membership_data: MembershipCreate,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Create a new membership plan
    """
    try:
        # Check if membership with this name already exists
        existing_membership = session.exec(
            select(Membership).where(Membership.name == membership_data.name)
        ).first()

        if existing_membership:
            raise HTTPException(status_code=400, detail="Membership with this name already exists")

        membership = Membership(
            name=membership_data.name,
            description=membership_data.description,
            discount_percentage=membership_data.discount_percentage,
            duration_months=membership_data.duration_months
        )

        session.add(membership)
        session.commit()
        session.refresh(membership)

        membership_dict = MembershipRead(
            id=membership.id,
            name=membership.name,
            description=membership.description,
            discount_percentage=membership.discount_percentage,
            duration_months=membership.duration_months,
            created_at=membership.created_at,
            updated_at=membership.updated_at
        )

        return {
            "status": "success",
            "data": membership_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create membership: {str(e)}")


@router.put("/memberships/{membership_id}")
async def update_membership(
    membership_id: int,
    membership_data: MembershipUpdate,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing membership plan
    """
    try:
        membership = session.get(Membership, membership_id)
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")

        # Update fields if provided
        update_data = membership_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(membership, field, value)

        session.add(membership)
        session.commit()
        session.refresh(membership)

        membership_dict = MembershipRead(
            id=membership.id,
            name=membership.name,
            description=membership.description,
            discount_percentage=membership.discount_percentage,
            duration_months=membership.duration_months,
            created_at=membership.created_at,
            updated_at=membership.updated_at
        )

        return {
            "status": "success",
            "data": membership_dict
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update membership: {str(e)}")


@router.delete("/memberships/{membership_id}")
async def delete_membership(
    membership_id: int,
    current_user: UserRead = Depends(get_current_admin_user),
    session: Session = Depends(get_session)
):
    """
    Delete a membership plan
    """
    try:
        membership = session.get(Membership, membership_id)
        if not membership:
            raise HTTPException(status_code=404, detail="Membership not found")

        session.delete(membership)
        session.commit()

        return {
            "status": "success",
            "message": "Membership deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete membership: {str(e)}")