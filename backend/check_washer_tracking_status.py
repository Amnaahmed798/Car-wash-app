"""
Check washer tracking status to diagnose why washers aren't showing on admin map.
"""

import os
from sqlalchemy import create_engine, text
from datetime import datetime

def check_washer_tracking():
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    )
    engine = create_engine(database_url)

    with engine.connect() as conn:
        print("=" * 80)
        print("WASHER TRACKING STATUS REPORT")
        print("=" * 80)

        # Check washers with and without location
        print("\n1. WASHER LOCATION STATUS")
        print("-" * 80)
        washers = conn.execute(text("""
            SELECT id, full_name, email, latitude, longitude, service_area
            FROM users
            WHERE role = 'WASHER'
            ORDER BY full_name
        """)).fetchall()

        print(f"Total washers: {len(washers)}")
        with_location = [w for w in washers if w.latitude and w.longitude]
        without_location = [w for w in washers if not w.latitude or not w.longitude]

        print(f"  With GPS location: {len(with_location)}")
        print(f"  Without GPS location: {len(without_location)}")

        if without_location:
            print("\n  Washers without location:")
            for w in without_location:
                print(f"    - {w.full_name} (ID: {str(w.id)[:8]}...)")

        # Check booking statuses and assignments
        print("\n2. BOOKING STATUS BREAKDOWN")
        print("-" * 80)
        status_counts = conn.execute(text("""
            SELECT status, COUNT(*) as count
            FROM bookings
            GROUP BY status
            ORDER BY count DESC
        """)).fetchall()
        for status in status_counts:
            print(f"  {status.status}: {status.count} bookings")

        # Check assignments by status
        print("\n3. ASSIGNMENT STATUS BREAKDOWN")
        print("-" * 80)
        assignment_statuses = conn.execute(text("""
            SELECT a.status, COUNT(*) as count
            FROM booking_assignments a
            GROUP BY a.status
            ORDER BY count DESC
        """)).fetchall()
        for status in assignment_statuses:
            print(f"  {status.status}: {status.count} assignments")

        # Check assignments with washers that have location
        print("\n4. ASSIGNMENTS WITH WASHER LOCATIONS")
        print("-" * 80)
        query = """
            SELECT
                b.id as booking_id,
                b.status as booking_status,
                a.status as assignment_status,
                a.washer_id,
                w.full_name,
                w.latitude,
                w.longitude
            FROM booking_assignments a
            JOIN bookings b ON a.booking_id = b.id
            JOIN users w ON a.washer_id = w.id
            WHERE w.latitude IS NOT NULL AND w.longitude IS NOT NULL
            ORDER BY b.status, a.status
        """
        matching = conn.execute(text(query)).fetchall()
        print(f"Assignments where washer has location: {len(matching)}")

        if matching:
            print("\n  Detailed breakdown:")
            current_booking = None
            for m in matching:
                if current_booking != m.booking_id:
                    current_booking = m.booking_id
                    print(f"\n  Booking {str(current_booking)[:8]}... (status: {m.booking_status}):")
                print(f"    - {m.full_name}: assignment_status={m.assignment_status}, lat={float(m.latitude):.6f}, lon={float(m.longitude):.6f}")

        # Check what the admin tracking API would return
        print("\n5. WHAT ADMIN TRACKING API WOULD RETURN")
        print("-" * 80)
        api_query = """
            SELECT
                b.id as booking_id,
                b.status as booking_status,
                a.status as assignment_status,
                a.washer_id,
                w.full_name,
                w.latitude,
                w.longitude
            FROM bookings b
            JOIN booking_assignments a ON b.id = a.booking_id
            JOIN users w ON a.washer_id = w.id
            WHERE b.status = 'ON_THE_WAY'
                AND w.latitude IS NOT NULL
                AND w.longitude IS NOT NULL
        """
        api_results = conn.execute(text(api_query)).fetchall()
        print(f"Bookings with ON_THE_WAY status and washers with location: {len(api_results)}")
        if not api_results:
            print("  ⚠️  This explains why the admin tracking map is empty!")
            print("  The API requires booking.status = 'ON_THE_WAY' but there are no such bookings.")

            # Check for any bookings with ON_THE_WAY status
            on_the_way = conn.execute(text("""
                SELECT COUNT(*) as count FROM bookings WHERE status = 'ON_THE_WAY'
            """)).scalar()
            print(f"\n  Bookings with ON_THE_WAY status: {on_the_way}")

            if on_the_way == 0:
                print("  → No bookings have ON_THE_WAY status yet. Bookings need to be in that status to appear on admin tracking map.")

        conn.close()

if __name__ == "__main__":
    check_washer_tracking()
