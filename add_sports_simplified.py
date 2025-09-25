#!/usr/bin/env python3
"""
Script to add sports to the simplified database structure.
"""

import psycopg2
from psycopg2 import sql

def add_sports():
    """Add sports to the simplified database"""
    print("Adding sports to the database...")
    print("=" * 40)
    
    # List of sports to add
    sports_list = [
        "SOCCER",
        "40+ SOCCER",
        "NETBALL",
        "40+ NETBALL",
        "VOLLEYBALL FEMALE",
        "VOLLEYBALL MALE",
        "VOLLEYBALL MIXED",
        "POOL/ SINGLES",
        "POOL/ DOUBLES",
        "DARTS",
        "TABLE TENNIS SINGLES (M)",
        "TABLE TENNIS SINGLES (F)",
        "TABLE TENNIS MIX",
        "LAWN TENNIS SINGLES (F)",
        "LAWN TENNIS SINGLES (M)",
        "LAWN TENNIS MIX",
        "21KM ROAD RUNNING",
        "10KM ROAD RUNNING",
        "5KM FUN WALK",
        "TUG OF WAR",
        "GOLF",
        "OWELA",
        "FISHING",
        "CYCLING",
        "MORABA-RABA/MHELE",
        "RINGBOARD",
        "CHESS",
        "ATHLETICS 100M (M)",
        "ATHLETICS 100M(F)",
        "RELAY",
        "HIKING",
        "AEROBATHON",
        "SNOOKER",
        "CRICKET"
    ]
    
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
        
        # Add each sport to the database
        added_count = 0
        for sport_name in sports_list:
            try:
                cursor.execute(
                    "INSERT INTO sports (name) VALUES (%s)",
                    (sport_name,)
                )
                print(f"✓ Added: {sport_name}")
                added_count += 1
            except Exception as e:
                print(f"✗ Failed to add {sport_name}: {e}")
        
        # Commit the changes
        conn.commit()
        
        # Verify the sports were added
        cursor.execute("SELECT COUNT(*) FROM sports")
        result = cursor.fetchone()
        total_sports = result[0] if result else 0
        
        conn.close()
        
        print(f"\nSuccessfully added {added_count} sports to the database!")
        print(f"Total sports in database: {total_sports}")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    add_sports()