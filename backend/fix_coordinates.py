import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User

# Correct coordinates for Saudi cities
CORRECT_COORDS = {
    "aliza": {"lat": 21.5433, "lon": 39.1728, "city": "Jeddah"},
    "amna": {"lat": 24.7136, "lon": 46.6753, "city": "Riyadh"},
}

with Session(engine) as session:
    for name, coords in CORRECT_COORDS.items():
        washer = session.exec(select(User).where(User.full_name == name)).first()
        if washer:
            print(f"Fixing {name}: OLD lat={washer.latitude}, lon={washer.longitude}")
            washer.latitude = coords["lat"]
            washer.longitude = coords["lon"]
            session.add(washer)
            session.commit()
            session.refresh(washer)
            print(f"  NEW lat={washer.latitude}, lon={washer.longitude} ({coords['city']})")
        else:
            print(f"ERROR: {name} not found!")

    print("\nAll washers updated!")
