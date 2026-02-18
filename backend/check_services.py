import os
os.environ["DATABASE_URL"] = "postgresql://neondb_owner:npg_JbDWT2XSLiG0@ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require"

from src.database import engine
from sqlmodel import Session, select
from src.models.service_models import Service, SubService

with Session(engine) as session:
    services = session.exec(select(Service).where(Service.is_active == True)).all()
    print(f"Active services: {len(services)}\n")
    
    for s in services:
        print(f"Service: {s.name}")
        print(f"  Description: {s.description}")
        print(f"  Base price: {s.base_price}")
        subservices = session.exec(select(SubService).where(SubService.service_id == s.id)).all()
        if subservices:
            print(f"  Sub-services ({len(subservices)}):")
            for sub in subservices:
                print(f"    - {sub.name}: {sub.price} SAR")
        print()
