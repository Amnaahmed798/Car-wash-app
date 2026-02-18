import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

import asyncio
from src.database import engine
from src.services.assignment_service import AssignmentService
from sqlmodel import Session

def formatDuration(minutes):
    if minutes is None:
        return "-"
    if minutes < 60:
        return f"{minutes}m"
    hours = minutes // 60
    mins = minutes % 60
    if mins == 0:
        return f"{hours}h"
    return f"{hours}h {mins}m"

async def main():
    with Session(engine) as session:
        service = AssignmentService(session)
        result = await service.get_suggested_washers_response("e1137af0-b26a-417d-a45e-f6a710232a7b")
        print("\n" + "="*100)
        print("BOOKING:")
        print(f"  Location: {result['booking']['location']}")
        print(f"  Time: {result['booking']['booking_date']}")
        print(f"  Team size: {result['booking']['team_size']}")
        print("\n" + "="*100)
        print("SUGGESTED WASHERS (sorted by distance - nearest first):")
        print(f"{'Name':<12} {'Status':<8} {'Booking St':<10} {'Free In':<12} {'Dist(km)':<12} {'ETA Arrival'}")
        print("-"*100)
        for w in result['suggested_washers']:
            status = "✓ Free" if w['is_available'] else "✗ Busy"
            booking_st = w.get('current_booking_status', '-')[:10] if w.get('current_booking_status') else '-'
            free_in = formatDuration(w.get('minutes_until_free')) if w.get('minutes_until_free') else '-'
            eta = w['estimated_arrival'].replace('T', ' ')[:19] if 'T' in w['estimated_arrival'] else w['estimated_arrival'][:19]
            print(f"{w['name']:<12} {status:<8} {booking_st:<10} {free_in:<12} {w['distance_km']:<12.1f} {eta}")
        print("="*100)

        print("\nKEY:")
        print("  Status: ✓ Free = available now, ✗ Busy = has existing booking")
        print("  Booking St: status of conflicting booking (ASSIGNED, ACCEPTED, etc.)")
        print("  Free In: how long until washer becomes free (only for busy washers)")
        print("  Dist(km): distance from washer to booking location")
        print("  ETA Arrival: when washer would arrive if assigned now")

if __name__ == "__main__":
    asyncio.run(main())
