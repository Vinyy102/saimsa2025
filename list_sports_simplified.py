#!/usr/bin/env python3
"""
Script to list all sports in the simplified database.
"""

import psycopg2

def list_sports():
    """List all sports in the database"""
    print("Listing all sports in the database...")
    print("=" * 40)
    
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="saimsa_db",
            user="saimsa_user",
            password="saimsa_pass"
        )
        
        cursor = conn.cursor()
        
        # Get all sports
        cursor.execute("SELECT id, name, created_at FROM sports ORDER BY name")
        sports = cursor.fetchall()
        
        print(f"Found {len(sports)} sports:")
        print("-" * 40)
        
        for sport in sports:
            print(f"{sport[0]:2d}. {sport[1]} (Added: {sport[2]})")
        
        conn.close()
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    list_sports()