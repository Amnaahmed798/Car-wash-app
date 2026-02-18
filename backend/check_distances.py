import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, UserRole
from src.services.assignment_service import AssignmentService
from math import radians, sin, cos, sqrt, atan2

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = sin(dlat/2)**2 + cos(lat1_rad)*cos(lat2_rad)*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return round(R * c, 2)

# Madinah coordinates (the booking location)
MADINA_LAT = 24.5247
MADINA_LON = 39.5692

print("Distance from Madinah to each washer:")
print("="*60)

with Session(engine) as session:
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    for w in washers:
        if w.latitude and w.longitude:
            dist = haversine(MADINA_LAT, MADINA_LON, w.latitude, w.longitude)
            print(f"{w.full_name:<15} {w.service_area:<15} {dist} km")
