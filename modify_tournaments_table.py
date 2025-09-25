#!/usr/bin/env python3
"""
Script to modify the tournaments table structure:
- Add 'sport_id' column referencing sports table
"""

import psycopg2

def modify_tournaments_table():
    """Modify the tournaments table structure"""
    print("Modifying tournaments table structure...")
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
        
        # Check if the sport_id column already exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'tournaments' AND column_name = 'sport_id'
        """)
        
        result = cursor.fetchone()
        
        # Add 'sport_id' column if it doesn't exist
        if result:
            print("✓ 'sport_id' column already exists in tournaments table")
        else:
            print("Adding 'sport_id' column to tournaments table...")
            try:
                cursor.execute("ALTER TABLE tournaments ADD COLUMN sport_id INTEGER REFERENCES sports(id)")
                print("✓ Added 'sport_id' column with reference to sports table")
            except Exception as e:
                print(f"✗ Failed to add 'sport_id' column: {e}")
        
        # Commit the changes
        conn.commit()
        
        # Verify the new structure
        print("\nVerifying new table structure...")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'tournaments'
            ORDER BY ordinal_position
        """)
        
        columns = cursor.fetchall()
        print("Tournaments table structure:")
        for column in columns:
            print(f"  {column[0]}: {column[1]} (nullable: {column[2]})")
        
        conn.close()
        print("\nTournaments table modification completed successfully!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    modify_tournaments_table()