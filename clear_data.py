#!/usr/bin/env python3
"""
Simple script to clear ALL data from the database.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlmodel import Session, delete
from src.models.database_models import Service, Pricing
from src.models.auth_models import User, Verification, Booking
from src.database import engine

def clear_all_data():
    """Clear ALL data from all tables in the database"""
    with Session(engine) as session:
        # Clear data in the correct order to respect foreign key constraints
        print("Clearing booking data...")
        session.exec(delete(Booking))
        session.commit()
        print("Cleared booking data")

        print("Clearing verification data...")
        session.exec(delete(Verification))
        session.commit()
        print("Cleared verification data")

        print("Clearing pricing data...")
        session.exec(delete(Pricing))
        session.commit()
        print("Cleared pricing data")

        print("Clearing service data...")
        session.exec(delete(Service))
        session.commit()
        print("Cleared service data")

        print("Clearing user data...")
        session.exec(delete(User))
        session.commit()
        print("Cleared user data")

        print("\nSuccessfully cleared ALL data from the database!")
        print("The database is now completely empty.")

if __name__ == "__main__":
    print("\nClearing ALL data from the database...")
    clear_all_data()
    print("All data cleared successfully!")