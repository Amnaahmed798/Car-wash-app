import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User

with Session(engine) as session:
    washers = session.exec(
        select(User)
        .where(User.role == "WASHER")
    ).all()
    
    print(f"Found {len(washers)} washers:")
    print("-" * 120)
    for w in washers:
        lat_status = "✓" if w.latitude else "✗"
        lon_status = "✓" if w.longitude else "✗"
        print(f"{w.full_name:15} | lat: {lat_status} | lon: {lon_status} | coords: ({w.latitude}, {w.longitude})")
