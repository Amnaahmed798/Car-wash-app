import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select, update
from src.models.auth_models import User

with Session(engine) as session:
    # Update amna with correct Riyadh coordinates
    stmt = update(User).where(User.full_name == "amna").values(
        latitude=24.7136,
        longitude=46.6753
    )
    result = session.exec(stmt)
    session.commit()
    print(f"Updated {result} row(s) for amna")
    
    # Verify
    amna = session.exec(select(User).where(User.full_name == "amna")).first()
    print(f"amna now: lat={amna.latitude}, lon={amna.longitude}")
