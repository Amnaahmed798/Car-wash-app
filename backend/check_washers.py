import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User, UserRole

with Session(engine) as session:
    washers = session.exec(select(User).where(User.role == UserRole.WASHER)).all()
    print(f"Total washers: {len(washers)}")
    print("-" * 100)
    for w in washers:
        print(f"{w.full_name:20} | lat={w.latitude:10.6f}, lon={w.longitude:11.6f} | {w.service_area}")
