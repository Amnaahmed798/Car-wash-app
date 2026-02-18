#!/usr/bin/env python3
"""
Raw SQL script to verify email for a specific user
"""

import sys
import psycopg2
from urllib.parse import urlparse

def manual_verify_email_raw(email_address):
    """Manually verify email for a user using raw SQL"""

    # Connect to the database with direct parameters
    conn = psycopg2.connect(
        host="ep-dry-cell-adx8mlgj-pooler.c-2.us-east-1.aws.neon.tech",
        port=5432,
        database="neondb",
        user="neondb_owner",
        password="npg_JbDWT2XSLiG0",
        sslmode='require',
        channel_binding='require'
    )

    try:
        cursor = conn.cursor()

        # First, let's find the user
        find_query = "SELECT id, email, full_name, email_verified FROM users WHERE email = %s;"
        cursor.execute(find_query, (email_address,))
        result = cursor.fetchone()

        if not result:
            print(f"User with email {email_address} not found!")
            return False

        user_id, email, full_name, email_verified = result
        print(f"Found user: {full_name} ({email}) - Current email_verified: {email_verified}")

        if email_verified:
            print("Email is already verified!")
            return True

        # Update the email_verified field
        update_query = "UPDATE users SET email_verified = true WHERE email = %s RETURNING id;"
        cursor.execute(update_query, (email_address,))
        updated_result = cursor.fetchone()

        if updated_result:
            conn.commit()
            print(f"Successfully verified email for {full_name} ({email})")
            return True
        else:
            print("No rows were updated")
            return False

    except Exception as e:
        print(f"Error occurred: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python raw_verify_email.py <email_address>")
        sys.exit(1)

    email = sys.argv[1]
    success = manual_verify_email_raw(email)

    if success:
        print("Email verification completed successfully!")
    else:
        print("Email verification failed!")
        sys.exit(1)