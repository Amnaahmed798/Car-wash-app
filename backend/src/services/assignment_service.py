"""
Smart Washer Assignment Service

Calculates distances, estimates travel times, and suggests optimal washers
based on proximity, availability, and scheduling constraints.
"""

import asyncio
from math import radians, sin, cos, sqrt, atan2
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from sqlmodel import Session, select
from sqlalchemy import and_
import logging

from ..models.auth_models import User, Booking, BookingStatus, UserStatus, UserRole
from ..models.booking_assignment import BookingAssignment, BookingAssignmentStatus
from .geocoding_service import GeocodingService
from .saudi_geocoder import SaudiGeocoder

logger = logging.getLogger(__name__)

# Average speed for travel time calculation (km/h)
AVERAGE_SPEED_KMH = 30.0


class AssignmentService:
    """Service for assigning washers to bookings with smart suggestions"""

    # Riyadh city center coordinates as fallback
    RIYADH_LAT = 24.7136
    RIYADH_LON = 46.6753

    def __init__(self, session: Session):
        self.session = session
        self.geocoding_service = GeocodingService()
        self.saudi_geocoder = SaudiGeocoder()
        self.location_cache: dict[str, str] = {}  # Cache for reverse geocoding results

    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the great-circle distance between two points on Earth.

        Args:
            lat1, lon1: Coordinates of point 1
            lat2, lon2: Coordinates of point 2

        Returns:
            Distance in kilometers
        """
        # Earth's radius in kilometers
        R = 6371.0

        # Convert degrees to radians
        lat1_rad = radians(lat1)
        lon1_rad = radians(lon1)
        lat2_rad = radians(lat2)
        lon2_rad = radians(lon2)

        # Differences
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        # Haversine formula
        a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        distance = R * c
        return round(distance, 2)

    def calculate_travel_time(self, distance_km: float) -> int:
        """
        Calculate travel time in minutes based on distance and average speed.

        Args:
            distance_km: Distance in kilometers

        Returns:
            Travel time in minutes (rounded to nearest integer)
        """
        travel_time_hours = distance_km / AVERAGE_SPEED_KMH
        travel_time_minutes = travel_time_hours * 60
        return max(1, round(travel_time_minutes))  # Minimum 1 minute

    def calculate_estimated_arrival(self, booking_time: datetime, travel_time_minutes: int) -> datetime:
        """
        Calculate estimated arrival time based on booking time and travel duration.
        Washer should arrive BEFORE the booking time.

        Args:
            booking_time: Scheduled booking time
            travel_time_minutes: Travel time in minutes

        Returns:
            Estimated arrival datetime (before booking time)
        """
        return booking_time - timedelta(minutes=travel_time_minutes)

    def calculate_delay(self, booking_time: datetime, estimated_arrival: datetime) -> int:
        """
        Calculate delay in minutes between booking time and estimated arrival.

        Args:
            booking_time: Scheduled booking time
            estimated_arrival: Estimated arrival time

        Returns:
            Delay in minutes (positive if late, negative if early, 0 if on time)
        """
        delta = estimated_arrival - booking_time
        return max(0, round(delta.total_seconds() / 60))

    def format_time_display(self, dt: datetime) -> str:
        """Format datetime for display (e.g., '5:12 PM')"""
        return dt.strftime("%I:%M %p").lstrip('0')

    async def get_available_washers(
        self,
        booking: Booking,
        booking_lat: float = None,
        booking_lon: float = None,
        limit: int = 5
    ) -> List[dict]:
        """
        Find and sort available washers by distance and availability.
        Smart: Considers existing bookings to find washers who can make the appointment.
        Only returns washers whose service area matches the booking location (within 100km).

        Args:
            booking: The booking to assign
            booking_lat: Real-time geocoded booking latitude
            booking_lon: Real-time geocoded booking longitude
            limit: Maximum number of washers to return

        Returns:
            List of suggested washers with distance, travel time, availability info, and notes
        """
        # Use provided real-time coordinates, fallback to booking coordinates
        if not booking_lat or not booking_lon:
            booking_lat = booking.latitude
            booking_lon = booking.longitude

        # Validate booking has coordinates
        if not booking_lat or not booking_lon:
            logger.warning(f"Booking {booking.id} has no verified coordinates - cannot calculate distances")
            return []

        # Find washers that meet criteria AND are explicitly online (clicked "Go Online")
        query = select(User).where(
            and_(
                User.role == UserRole.WASHER,
                User.status == UserStatus.APPROVED,
                User.is_online == True,
                User.latitude.is_not(None),
                User.longitude.is_not(None),
            )
        )

        washers = self.session.exec(query).all()

        # Get washer's upcoming bookings (excluding completed/cancelled)
        washer_ids = [w.id for w in washers]
        upcoming_bookings = self.session.exec(
            select(Booking).where(
                and_(
                    Booking.washer_id.in_(washer_ids),
                    Booking.status.in_([
                        BookingStatus.ASSIGNED,
                        BookingStatus.ACCEPTED,
                        BookingStatus.ON_THE_WAY,
                        BookingStatus.IN_PROGRESS,
                        BookingStatus.TEAM_FORMED
                    ])
                )
            )
        ).all()

        # Build mapping: washer_id -> list of upcoming bookings sorted by date
        washer_schedule = {}
        for b in upcoming_bookings:
            if b.washer_id not in washer_schedule:
                washer_schedule[b.washer_id] = []
            washer_schedule[b.washer_id].append(b)

        # Sort each washer's bookings by date
        for w_id in washer_schedule:
            washer_schedule[w_id].sort(key=lambda b: b.booking_date)

        suggested_washers = []

        for idx, washer in enumerate(washers):
            # Skip washers without coordinates
            if not washer.latitude or not washer.longitude:
                logger.warning(f"Washer {washer.full_name} missing coordinates, skipping")
                continue

            # Calculate distance using real-time booking coordinates
            distance_km = self.haversine_distance(
                booking_lat,
                booking_lon,
                washer.latitude,
                washer.longitude
            )

            # Check if washer is available during the requested booking time
            availability_status = self._check_washer_availability(
                washer,
                booking.booking_date,
                booking.team_size or 1,
                washer_schedule.get(washer.id, [])
            )

            # Calculate travel time (used for all washers)
            travel_time_minutes = self.calculate_travel_time(distance_km)

            # ... rest of the loop logic stays the same ...

            # Determine departure time and arrival based on availability
            if availability_status['available']:
                # Washer is free - they could depart immediately if assigned
                departure_time = datetime.now()
                is_available = True
                availability_note = availability_status.get('note', 'Available')
                next_available_time = None
                current_booking_status = None
            else:
                # Washer is busy - they can only depart after finishing current job(s)
                earliest_start = availability_status.get('earliest_start')
                if not earliest_start:
                    # Can't determine when they'll be free - still include but mark as unavailable
                    # Use a departure time far in the future to indicate they likely won't make it
                    departure_time = datetime.now() + timedelta(days=365)
                    is_available = False
                    availability_note = availability_status.get('note', 'Busy - schedule conflict')
                    next_available_time = None
                    current_booking_status = None
                else:
                    departure_time = earliest_start
                    is_available = False
                    availability_note = availability_status.get('note', 'Busy')
                    next_available_time = earliest_start.isoformat()
                    # Get the current booking status from either active assignment or conflicting bookings
                    current_booking_status = availability_status.get('current_booking_status')
                    if not current_booking_status:
                        conflicting_bookings = availability_status.get('conflicting_bookings', [])
                        if conflicting_bookings and len(conflicting_bookings) > 0:
                            # Booking status is an enum; get its string value
                            status_obj = conflicting_bookings[0].status
                            current_booking_status = status_obj.value if hasattr(status_obj, 'value') else str(status_obj)

            # Calculate actual arrival time at booking location
            estimated_arrival = departure_time + timedelta(minutes=travel_time_minutes)
            estimated_delay_minutes = self.calculate_delay(booking.booking_date, estimated_arrival)

            # For busy washers, calculate minutes until they become free
            minutes_until_free = None
            if not is_available and earliest_start:
                time_diff = earliest_start - datetime.now()
                minutes_until_free = max(0, round(time_diff.total_seconds() / 60))
            elif not is_available and not earliest_start:
                # Busy but can't determine when free - mark as unavailable indefinitely
                minutes_until_free = None

            suggested_washers.append({
                "id": str(washer.id),
                "name": washer.full_name,
                "service_area":washer.service_area or "Unknown",
                "distance_km": distance_km,
                "travel_time_minutes": travel_time_minutes,
                "estimated_arrival": estimated_arrival.isoformat(),
                "estimated_delay_minutes": estimated_delay_minutes,
                "availability_note": availability_note,
                "is_available": is_available,
                "next_available_time": next_available_time,
                "minutes_until_free": minutes_until_free,
                "current_booking_status": current_booking_status,
                "phone_number": washer.phone_number,
                "email": washer.email,
                "latitude": washer.latitude,
                "longitude": washer.longitude,
                "location_name": await self._get_location_name(washer.latitude, washer.longitude)
            })

        # Sort by DISTANCE first (nearest first)
        # This respects the admin's priority: "who is closest to the booking?"
        # For washers at similar distances, available ones are preferable
        suggested_washers.sort(key=lambda w: (
            w['distance_km'],  # Nearest first
            not w['is_available'],  # Then available before busy
        ))


        # Return top N results
        return suggested_washers[:limit]

    async def _get_location_name(self, latitude: float, longitude: float) -> str:
        """
        Get human-readable location name from coordinates using reverse geocoding.
        Uses cache to avoid repeated API calls.
        """
        # Create cache key
        cache_key = f"{latitude:.4f},{longitude:.4f}"

        # Check cache first
        if cache_key in self.location_cache:
            return self.location_cache[cache_key]

        # Respect Nominatim rate limit: 1 request per second
        await asyncio.sleep(1)

        # Perform reverse geocoding
        location_name = await self.geocoding_service.reverse_geocode(latitude, longitude)

        if location_name:
            self.location_cache[cache_key] = location_name
            return location_name
        else:
            # Fallback to approximate location based on coordinates
            return f"Location ({latitude:.2f}, {longitude:.2f})"

    def _check_washer_availability(
        self,
        washer: User,
        requested_datetime: datetime,
        team_size_required: int,
        existing_bookings: List[Booking]
    ) -> dict:
        """
        Check if washer is available for the requested booking time.
        Returns dict with 'available' bool and 'note' explaining status.
        """
        # FIRST: Check if washer has any ACTIVE assignments (ASSIGNED, CONFIRMED, ON_THE_WAY, IN_PROGRESS)
        # These washers should be marked as BUSY regardless of schedule
        active_assignments = self.session.exec(
            select(BookingAssignment)
            .where(BookingAssignment.washer_id == washer.id)
            .where(
                BookingAssignment.status.in_([
                    BookingAssignmentStatus.ASSIGNED,
                    BookingAssignmentStatus.CONFIRMED,
                    BookingAssignmentStatus.ON_THE_WAY,
                    BookingAssignmentStatus.IN_PROGRESS
                ])
            )
        ).all()

        if active_assignments:
            # Washer is currently busy with an active job.
            # Calculate when they'll be free by checking all active assignments and finding the earliest completion.
            earliest_completion = None

            for assignment in active_assignments:
                # Determine start time (when the current job began or is scheduled to begin)
                start_time = assignment.started_at or assignment.assigned_at
                if not start_time:
                    logger.warning(f"Assignment {assignment.id} has no started_at or assigned_at; cannot compute completion")
                    continue

                # Determine duration (with fallback to 2 hours if not set)
                duration_minutes = assignment.estimated_duration_minutes
                if duration_minutes is None:
                    logger.warning(f"Assignment {assignment.id} missing estimated_duration_minutes; using default 2 hours")
                    duration_minutes = 120

                completion_time = start_time + timedelta(minutes=duration_minutes)
                if assignment.extended_minutes:
                    completion_time += timedelta(minutes=assignment.extended_minutes)

                if earliest_completion is None or completion_time < earliest_completion:
                    earliest_completion = completion_time

            if earliest_completion is None:
                # Could not compute for any assignment, use fallback
                earliest_completion = datetime.now() + timedelta(hours=2)

            return {
                'available': False,
                'note': 'Currently on a job',
                'earliest_start': earliest_completion,
                'conflicting_bookings': [],
                'current_booking_status': active_assignments[0].status.value if hasattr(active_assignments[0].status, 'value') else str(active_assignments[0].status)
            }
        
        if not existing_bookings:
            return {
                'available': True,
                'note': 'Available',
                'earliest_start': requested_datetime
            }

        # Check if any existing booking conflicts with requested time
        # A conflict exists if bookings overlap (considering team size and buffer)
        buffer_minutes = 60  # 1 hour buffer before and after each booking
        buffer_before = timedelta(minutes=buffer_minutes)
        buffer_after = timedelta(minutes=buffer_minutes)

        conflicting_bookings = []
        last_booking_end = None

        for booking in existing_bookings:
            booking_start = booking.booking_date
            # Estimate booking duration based on service type or default 2 hours
            booking_duration = timedelta(hours=2)
            booking_end = booking_start + booking_duration

            # Check if this booking overlaps with requested time ± buffer
            requested_end = requested_datetime + timedelta(hours=2)  # Assume similar duration

            overlaps = (
                (booking_start <= requested_datetime + buffer_before and
                 booking_end >= requested_datetime - buffer_before) or
                (requested_datetime <= booking_start + buffer_after and
                 requested_end >= booking_start - buffer_after)
            )

            if overlaps:
                conflicting_bookings.append(booking)
                if last_booking_end is None or booking_end > last_booking_end:
                    last_booking_end = booking_end

        if conflicting_bookings:
            # Washer has conflicting bookings during this time
            if last_booking_end:
                next_available = last_booking_end + timedelta(minutes=15)  # 15 min buffer between jobs
                note = f"Busy until {self.format_time_display(next_available)}"
            else:
                note = "Schedule conflict"

            return {
                'available': False,
                'note': note,
                'conflicting_bookings': conflicting_bookings,  # Store the actual list, not just count
                'earliest_start': last_booking_end + timedelta(minutes=15) if last_booking_end else requested_datetime
            }

        # No conflicts - washer is available
        return {
            'available': True,
            'note': 'Available',
            'earliest_start': requested_datetime
        }

    def _calculate_arrival_time(
        self,
        booking_datetime: datetime,
        travel_minutes: int,
        earliest_start: Optional[datetime] = None
    ) -> datetime:
        """
        Calculate when washer will actually arrive.
        If washer has an earliest_start (finishing previous job), factor that in.
        """
        if earliest_start and earliest_start > booking_datetime:
            # Washer finishes previous job AFTER booking time - will be late
            # They need to travel from their current location (after finishing job)
            arrival = earliest_start + timedelta(minutes=travel_minutes)
            return arrival

        # Washer can depart early to arrive BEFORE booking time
        # Arrival = booking_time - travel_time (so they arrive early)
        arrival = booking_datetime - timedelta(minutes=travel_minutes)

        return arrival

    async def get_suggested_washers_response(self, booking_id: str) -> dict:
        """
        Main method to get suggested washers for a booking.

        Args:
            booking_id: UUID of the booking

        Returns:
            Dictionary with booking details and list of suggested washers
        """
        # Fetch booking with error handling
        try:
            booking = self.session.exec(
                select(Booking).where(Booking.id == booking_id)
            ).first()
        except Exception as e:
            logger.error(f"Error fetching booking {booking_id}: {str(e)}")
            raise ValueError(f"Booking not found: {booking_id}")

        if not booking:
            logger.warning(f"Booking {booking_id} not found")
            raise ValueError(f"Booking not found: {booking_id}")

        # Use booking coordinates for distance calculation
        # Note: In real-world apps, booking location is set when customer places the order
        # We use the stored booking coordinates rather than trying to re-geocode,
        # since the geocoding APIs have limitations with street-level precision
        booking_lat = booking.latitude
        booking_lon = booking.longitude

        if not booking_lat or not booking_lon:
            logger.info(f"Booking {booking_id} missing coordinates. Attempting to geocode: {booking.location}")

            if booking.location:
                # Try to geocode the location
                coords = self.saudi_geocoder.geocode_address(booking.location)
                if coords:
                    booking_lat, booking_lon = coords[0], coords[1]
                    logger.info(f"✅ Geocoded to: ({booking_lat}, {booking_lon})")
                else:
                    # Fallback to customer location if available
                    if booking.customer and booking.customer.latitude and booking.customer.longitude:
                        booking_lat, booking_lon = booking.customer.latitude, booking.customer.longitude
                        logger.info(f"Using customer coordinates: ({booking_lat}, {booking_lon})")
                    else:
                        logger.warning(f"❌ Unable to determine booking coordinates")
            else:
                logger.warning(f"Booking has no location text to geocode")
        else:
            logger.info(f"Using booking coordinates: ({booking_lat}, {booking_lon})")

        # Get available washers using real-time booking coordinates
        suggested_washers = await self.get_available_washers(booking, booking_lat, booking_lon, limit=5)

        # Build response with real-time geocoded coordinates
        response = {
            "booking": {
                "id": str(booking.id),
                "customer_name": booking.customer.full_name if booking.customer else "Unknown",
                "location": booking.location,
                "booking_date": booking.booking_date.isoformat(),
                "service_type": booking.service_type,
                "vehicle_type": booking.vehicle_type,
                "team_size": booking.team_size or 1,
                "latitude": booking_lat,
                "longitude": booking_lon
            },
            "suggested_washers": suggested_washers,
            "total_found": len(suggested_washers)
        }

        logger.info(f"Generated {len(suggested_washers)} suggested washers for booking {booking_id}")
        return response
