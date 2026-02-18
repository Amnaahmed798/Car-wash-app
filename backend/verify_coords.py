import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.auth_models import User

with Session(engine) as session:
    amna = session.exec(select(User).where(User.full_name == "amna")).first()
    if amna:
        print(f"amna: lat={amna.latitude}, lon={amna.longitude}, service_area={amna.service_area}")
    else:
        print("amna not found!")
