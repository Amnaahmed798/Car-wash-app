from fastapi import APIRouter, HTTPException, Depends, WebSocket, WebSocketDisconnect, Query
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
import logging
import json
import uuid
from pydantic import BaseModel

from ...database import get_session
from ...models.auth_models import User, Booking, BookingStatus, UserRead
from ...models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from ...auth.jwt import get_current_admin_user, decode_jwt_token
from .websocket_manager import manager
from ...services.geocoding_service import GeocodingService
from datetime import datetime, timedelta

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
    Get all washers that are currently ON_THE_WAY or IN_PROGRESS with their live locations.
    Used for admin real-time tracking map.
    """
    try:
        # Get all bookings with tracking-capable statuses
        # These are: ASSIGNED, ACCEPTED, TEAM_FORMED, ON_THE_WAY, IN_PROGRESS
        tracking_bookings = session.exec(
            select(Booking).where(
                Booking.status.in_([
                    BookingStatus.ASSIGNED,
                    BookingStatus.ACCEPTED,
                    BookingStatus.TEAM_FORMED,
                    BookingStatus.ON_THE_WAY,
                    BookingStatus.IN_PROGRESS
                ])
            )
        ).all()

        tracking_data: List[WasherTrackingInfo] = []

        for booking in tracking_bookings:
            # Get all assignments for this booking
            assignments = session.exec(
                select(BookingAssignment).where(BookingAssignment.booking_id == booking.id)
            ).all()

            for assignment in assignments:
                # Get washer details
                washer = session.get(User, assignment.washer_id)
                if not washer or not washer.latitude or not washer.longitude:
                    continue  # Skip if no location data

                # Only include washers that have a location and are assigned to relevant bookings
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


@router.websocket("/ws/tracking")
async def websocket_tracking(
    websocket: WebSocket,
    token: Optional[str] = Query(None, description="JWT access token")
):
    """
    WebSocket endpoint for real-time tracking updates.
    Admin connects to receive live location updates for washers.
    Authentication via JWT token as query parameter.
    """
    # Authenticate token if provided
    if token:
        try:
            payload = decode_jwt_token(token)
            user_id = payload.get("sub")
            if user_id:
                # Verify user is admin (optional, can be done via get_current_admin_user dependency but not supported for WebSocket)
                # For now, just accept if token is valid
                client_id = f"admin_{user_id}"
            else:
                await websocket.close(code=4001, reason="Invalid token payload")
                return
        except Exception as e:
            logger.error(f"WebSocket authentication failed: {e}")
            await websocket.close(code=4001, reason="Authentication failed")
            return
    else:
        # For development, allow connections without token
        client_id = "admin_client"

    await manager.connect(websocket, client_id)
    logger.info(f"WebSocket client connected: {client_id}")

    try:
        # Send initial tracking data
        logger.info("Fetching initial tracking data...")
        gen = get_session()
        session = next(gen)
        try:
            # Get all bookings with tracking-capable statuses
            # Include: ASSIGNED, ACCEPTED, TEAM_FORMED, ON_THE_WAY, IN_PROGRESS
            tracking_bookings = session.exec(
                select(Booking).where(
                    Booking.status.in_([
                        BookingStatus.ASSIGNED,
                        BookingStatus.ACCEPTED,
                        BookingStatus.TEAM_FORMED,
                        BookingStatus.ON_THE_WAY,
                        BookingStatus.IN_PROGRESS
                    ])
                )
            ).all()
            logger.info(f"Found {len(tracking_bookings)} tracking bookings")

            # Geocode booking coordinates if missing
            geocoder = GeocodingService()
            for booking in tracking_bookings:
                if not booking.latitude or not booking.longitude:
                    if booking.location:
                        # Clean up location string - remove leading single letters and extra commas
                        location = booking.location.strip()
                        # Remove pattern like "A, " at the beginning
                        if location and len(location) > 2 and location[1] == ',' and location[0].isupper() and location[0].isalpha():
                            location = location[2:].strip()
                        logger.info(f"Booking {booking.id} missing coordinates, attempting geocoding...")
                        logger.info(f"Cleaned location: '{location}'")
                        try:
                            coords = await geocoder.geocode_address(location)
                            if coords:
                                booking.latitude = coords[0]
                                booking.longitude = coords[1]
                                session.add(booking)
                                logger.info(f"Geocoded booking {booking.id} coordinates: {coords}")
                            else:
                                logger.warning(f"Geocoding failed for booking {booking.id}: no coordinates returned")
                        except Exception as e:
                            logger.error(f"Geocoding error for booking {booking.id}: {e}")
                    else:
                        logger.warning(f"Booking {booking.id} has no location string")
            # Commit geocoded coordinates (sync commit, not async)
            session.commit()

            tracking_list = []
            for booking in tracking_bookings:
                logger.debug(f"Processing booking: {booking.id}, status: {booking.status}")
                assignments = session.exec(
                    select(BookingAssignment).where(BookingAssignment.booking_id == booking.id)
                ).all()

                for assignment in assignments:
                    washer = session.get(User, assignment.washer_id)
                    if not washer or not washer.latitude or not washer.longitude:
                        logger.debug(f"Skipping washer {assignment.washer_id}: missing GPS or washer not found")
                        continue

                    # Safely get customer name without accessing relationship that might fail
                    customer_name = f"Customer {booking.customer_id}"
                    try:
                        if booking.customer:
                            customer_name = booking.customer.full_name
                    except Exception as e:
                        logger.warning(f"Could not get customer name for booking {booking.id}: {e}")

                    tracking_list.append({
                        "washer_id": str(washer.id),
                        "full_name": washer.full_name,
                        "phone_number": washer.phone_number,
                        "profile_picture": washer.profile_picture,
                        "current_latitude": washer.latitude,
                        "current_longitude": washer.longitude,
                        "booking_id": str(booking.id),
                        "booking_location": booking.location,
                        "booking_latitude": booking.latitude,
                        "booking_longitude": booking.longitude,
                        "booking_status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                        "customer_name": customer_name,
                        "service_type": booking.service_type,
                        "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                        "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                        "last_updated": washer.updated_at.isoformat() if washer.updated_at else datetime.utcnow().isoformat()
                    })

            logger.info(f"Sending initial data with {len(tracking_list)} items")
            await websocket.send_json({
                "type": "initial",
                "data": tracking_list
            })
            logger.info("Initial data sent successfully")
        finally:
            session.close()

        # Keep connection alive and handle messages
        while True:
            data = await websocket.receive_text()
            # Currently just echo - could handle admin requests
            await websocket.send_json({"type": "pong", "timestamp": datetime.utcnow().isoformat()})

    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected: {client_id}")
        manager.disconnect(client_id)
    except Exception as e:
        import traceback
        logger.error(f"WebSocket error for {client_id}: {e}")
        logger.error(traceback.format_exc())
        manager.disconnect(client_id)
        # Re-raise to properly close the WebSocket
        raise


async def fetch_tracking_data(session: Session) -> List[dict]:
    """Helper to fetch current tracking data"""
    tracking_bookings = session.exec(
        select(Booking).where(
            Booking.status.in_([BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS])
        )
    ).all()

    tracking_list = []

    for booking in tracking_bookings:
        assignments = session.exec(
            select(BookingAssignment).where(BookingAssignment.booking_id == booking.id)
        ).all()

        for assignment in assignments:
            washer = session.get(User, assignment.washer_id)
            if not washer or not washer.latitude or not washer.longitude:
                continue

            tracking_list.append({
                "washer_id": str(washer.id),
                "full_name": washer.full_name,
                "phone_number": washer.phone_number,
                "profile_picture": washer.profile_picture,
                "current_latitude": washer.latitude,
                "current_longitude": washer.longitude,
                "booking_id": str(booking.id),
                "booking_location": booking.location,
                "booking_latitude": booking.latitude,
                "booking_longitude": booking.longitude,
                "booking_status": booking.status.value if hasattr(booking.status, 'value') else booking.status,
                "customer_name": booking.customer.full_name if booking.customer else f"Customer {booking.customer_id}",
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type.value if hasattr(booking.vehicle_type, 'value') else booking.vehicle_type,
                "status": assignment.status.value if hasattr(assignment.status, 'value') else assignment.status,
                "last_updated": washer.updated_at.isoformat() if washer.updated_at else datetime.utcnow().isoformat()
            })

    return tracking_list


async def broadcast_location_update(washer_id: str, session: Session = None):
    """
    Broadcast location update for a specific washer to all connected admin clients.
    Should be called when washer updates their location/profile.
    """
    try:
        # Get washer and their current booking
        from sqlalchemy import select
        import uuid
        try:
            washer_uuid = uuid.UUID(washer_id) if isinstance(washer_id, str) else washer_id
        except (ValueError, AttributeError):
            washer_uuid = washer_id
        washer = session.get(User, washer_uuid)
        if not washer or not washer.latitude or not washer.longitude:
            return

        # Find active bookings for this washer
        assignments = session.exec(
            select(BookingAssignment).where(
                BookingAssignment.washer_id == washer_uuid
            ).where(
                BookingAssignment.status.in_([BookingAssignmentStatus.ASSIGNED, BookingAssignmentStatus.CONFIRMED, BookingAssignmentStatus.ON_THE_WAY, BookingAssignmentStatus.IN_PROGRESS])
            )
        ).scalars().all()

        for assignment in assignments:
            booking = session.get(Booking, assignment.booking_id)
            if not booking or booking.status not in [BookingStatus.ON_THE_WAY, BookingStatus.IN_PROGRESS]:
                continue

            update_data = {
                "type": "location_update",
                "washer_id": str(washer.id),
                "full_name": washer.full_name,
                "current_latitude": washer.latitude,
                "current_longitude": washer.longitude,
                "booking_id": str(booking.id),
                "status": booking.status,
                "last_updated": washer.updated_at.isoformat() if washer.updated_at else datetime.utcnow().isoformat()
            }

            await manager.broadcast(update_data)
            break  # Only send for one active booking

    except Exception as e:
        import traceback
        logger.error(f"Error broadcasting location update: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")


@router.websocket("/ws/washer")
async def washer_websocket(
    websocket: WebSocket,
    token: Optional[str] = Query(None, description="JWT access token")
):
    """
    WebSocket endpoint for washers to send real-time location updates.
    Washer connects and sends GPS coordinates every few seconds.
    """
    if not token:
        await websocket.close(code=4001, reason="Authentication required")
        return

    try:
        payload = decode_jwt_token(token)
        user_id = payload.get("sub")
        if not user_id:
            await websocket.close(code=4001, reason="Invalid token")
            return
    except Exception as e:
        logger.error(f"WebSocket authentication failed: {e}")
        await websocket.close(code=4001, reason="Authentication failed")
        return

    await manager.connect(websocket, f"washer_{user_id}")
    logger.info(f"Washer WebSocket connected: washer_{user_id}")

    # Set washer as online and update last_seen on WebSocket connect
    logger.info(f"[DEBUG] About to create DB session for setting online")
    try:
        gen = get_session()
        session = next(gen)
        logger.info(f"[DEBUG] DB session created for online update")
        from ..models.auth_models import User
        logger.info(f"[DEBUG] About to fetch washer with ID: {user_id}")
        washer = session.get(User, uuid.UUID(user_id) if isinstance(user_id, str) else user_id)
        logger.info(f"[DEBUG] Washer fetch result: {washer}")
        if washer:
            logger.info(f"[DEBUG] Setting washer online...")
            washer.is_online = True
            washer.last_seen = datetime.utcnow()
            session.add(washer)
            session.commit()
            logger.info(f"Set washer {user_id} online via WebSocket connect")
        session.close()
    except Exception as e:
        logger.error(f"Error setting online status on connect: {e}")

    # Get fresh DB session for the connection loop
    logger.info(f"[DEBUG] About to create DB session for receive loop")
    gen = get_session()
    session = next(gen)
    logger.info(f"[DEBUG] DB session created for receive loop")

    try:
        logger.info(f"Entering WebSocket receive loop for washer {user_id}")
        while True:
            # Receive location update from washer
            logger.debug(f"Waiting for message from washer {user_id}...")
            data = await websocket.receive_text()
            logger.info(f"Received data from washer_{user_id}: {data[:200]}...")  # LOG INCOMING
            try:
                message = json.loads(data)
                latitude = message.get('latitude')
                longitude = message.get('longitude')
                logger.info(f"Parsed coordinates: lat={latitude}, lon={longitude}")  # LOG PARSED

                if latitude is None or longitude is None:
                    await websocket.send_json({"error": "Missing latitude or longitude"})
                    continue

                # Validate coordinates
                if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
                    await websocket.send_json({"error": "Invalid coordinates"})
                    continue

                # Update washer's location in database
                from ..models.auth_models import User
                washer = session.get(User, uuid.UUID(user_id) if isinstance(user_id, str) else user_id)
                if washer:
                    logger.info(f"Found washer {washer.id}, current location: ({washer.latitude}, {washer.longitude})")  # LOG BEFORE UPDATE
                    washer.latitude = latitude
                    washer.longitude = longitude
                    washer.updated_at = datetime.utcnow()
                    session.add(washer)
                    session.commit()
                    logger.info(f"Updated location for washer {user_id}: ({latitude}, {longitude})")  # Changed debug→info
                    logger.info(f"New location in DB: ({washer.latitude}, {washer.longitude})")  # CONFIRM AFTER COMMIT

                    # Broadcast to admin tracking
                    await broadcast_location_update(str(washer.id), session)

                    # Send acknowledgment
                    await websocket.send_json({"status": "ok", "message": "Location updated"})
                else:
                    await websocket.send_json({"error": "Washer not found"})

            except json.JSONDecodeError:
                await websocket.send_json({"error": "Invalid JSON"})
            except Exception as e:
                logger.error(f"Error processing location update: {e}")
                await websocket.send_json({"error": "Server error"})

    except WebSocketDisconnect:
        logger.info(f"Washer WebSocket disconnected: washer_{user_id}")
        # Set washer as offline and update last_seen on disconnect
        try:
            gen = get_session()
            session = next(gen)
            from ..models.auth_models import User
            washer = session.get(User, uuid.UUID(user_id) if isinstance(user_id, str) else user_id)
            if washer:
                washer.is_online = False
                washer.last_seen = datetime.utcnow()
                session.add(washer)
                session.commit()
                logger.info(f"Set washer {user_id} offline via WebSocket disconnect")
            session.close()
        except Exception as e:
            logger.error(f"Error setting offline status on disconnect: {e}")

        manager.disconnect(f"washer_{user_id}")
    except Exception as e:
        logger.error(f"WebSocket error for washer {user_id}: {e}")
        manager.disconnect(f"washer_{user_id}")


async def broadcast_status_update(booking_id: str, washer_id: str, status: str, session: Session = None):
    """
    Broadcast status update for a booking to all connected admin clients.
    Called when washer updates their booking status.
    """
    try:
        import uuid
        # Convert strings to UUIDs
        try:
            booking_uuid = uuid.UUID(booking_id) if isinstance(booking_id, str) else booking_id
            washer_uuid = uuid.UUID(washer_id) if isinstance(washer_id, str) else washer_id
        except (ValueError, AttributeError):
            booking_uuid = booking_id
            washer_uuid = washer_id

        # Get booking and washer details
        booking = session.get(Booking, booking_uuid)
        washer = session.get(User, washer_uuid)

        if not booking or not washer:
            return

        update_data = {
            "type": "status_update",
            "booking_id": str(booking.id),
            "washer_id": str(washer.id),
            "full_name": washer.full_name,
            "status": status,
            "last_updated": datetime.utcnow().isoformat()
        }

        await manager.broadcast(update_data)
        logger.info(f"Broadcasted status update: booking={booking_id}, washer={washer_id}, status={status}")

    except Exception as e:
        import traceback
        logger.error(f"Error broadcasting status update: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
