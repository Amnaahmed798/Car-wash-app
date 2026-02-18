import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, UserRole

with Session(engine) as session:
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print("WASHERS IN DATABASE:")
    print(f"{'Name':<12} {'Service Area':<15} {'Lat':<12} {'Lon':<12}")
    print("-"*60)
    for w in washers:
        lat = w.latitude if w.latitude else "NULL"
        lon = w.longitude if w.longitude else "NULL"
        print(f"{w.full_name:<12} {w.service_area[:15]:<15} {lat:<12} {lon:<12}")
