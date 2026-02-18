#!/usr/bin/env python3
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from database import Database
from sqlmodel import Session, select
from models.auth_models import User

db = Database()
try:
    with Session(db.engine) as session:
        washers = session.exec(select(User).where(User.role == "WASHER")).all()
        print(f"\nFound {len(washers)} washer(s):")
        for w in washers:
            print(f"  Email: {w.email}, Status: {w.status}, ID: {w.id}")
        if not washers:
            print("  No washers found in database!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.disconnect()
