import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User

with Session(engine) as session:
    # Clear coordinates for all washers (force them to use live GPS tracking)
    washers = session.exec(select(User).where(User.role == "WASHER")).all()
    
    print(f"Found {len(washers)} washers")
    print("-" * 80)
    
    for washer in washers:
        old_lat = washer.latitude
        old_lon = washer.longitude
        washer.latitude = None
        washer.longitude = None
        session.add(washer)
        print(f"{washer.full_name:15} | Cleared: ({old_lat}, {old_lon}) → (None, None)")
    
    session.commit()
    print("\n✓ All washer profile coordinates cleared!")
    print("✓ Washers must now enable GPS tracking to appear on map")
