"""
Test what the backend returns for suggested washers
"""
import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

import asyncio
from src.database import engine
from src.services.assignment_service import AssignmentService
from sqlmodel import Session

async def main():
    with Session(engine) as session:
        service = AssignmentService(session)
        result = await service.get_suggested_washers_response("e1137af0-b26a-417d-a45e-f6a710232a7b")
        print("\n" + "="*80)
        print("BOOKING:")
        print(f"  Location: {result['booking']['location']}")
        print(f"  Time: {result['booking']['booking_date']}")
        print(f"  Team size: {result['booking']['team_size']}")
        print("\n" + "="*80)
        print("SUGGESTED WASHERS:")
        print(f"{'Name':<15} {'Available':<12} {'Note':<30} {'Distance (km)':<15} {'ETA'}")
        print("-"*100)
        for w in result['suggested_washers']:
            print(f"{w['name']:<15} {str(w['is_available']):<12} {w['availability_note']:<30} {w['distance_km']:<15.1f} {w['estimated_arrival']}")
        print("="*80)

if __name__ == "__main__":
    asyncio.run(main())
