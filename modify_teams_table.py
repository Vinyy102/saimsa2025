#!/usr/bin/env python3
"""
Script to modify the teams table structure:
- Rename 'name' column to 'municipality'
- Add 'country' column
- Add 'sport_id' column referencing sports table
"""

import psycopg2

def modify_teams_table():
    """Modify the teams table structure"""
    print("Modifying teams table structure...")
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
        
        # Check if the table already has the new columns
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'teams' AND column_name IN ('municipality', 'country', 'sport_id')
        """)
        
        existing_columns = [row[0] for row in cursor.fetchall()]
        
        # Rename 'name' column to 'municipality' if it exists and municipality doesn't
        if 'name' not in existing_columns and 'municipality' in existing_columns:
            print("✓ Teams table already modified")
        else:
            print("Renaming 'name' column to 'municipality'...")
            try:
                cursor.execute("ALTER TABLE teams RENAME COLUMN name TO municipality")
                print("✓ Renamed 'name' column to 'municipality'")
            except Exception as e:
                print(f"✗ Failed to rename column: {e}")
        
        # Add 'country' column if it doesn't exist
        if 'country' in existing_columns:
            print("✓ 'country' column already exists")
        else:
            print("Adding 'country' column...")
            try:
                cursor.execute("ALTER TABLE teams ADD COLUMN country VARCHAR(100)")
                print("✓ Added 'country' column")
            except Exception as e:
                print(f"✗ Failed to add 'country' column: {e}")
        
        # Add 'sport_id' column if it doesn't exist
        if 'sport_id' in existing_columns:
            print("✓ 'sport_id' column already exists")
        else:
            print("Adding 'sport_id' column...")
            try:
                cursor.execute("ALTER TABLE teams ADD COLUMN sport_id INTEGER REFERENCES sports(id)")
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
            WHERE table_name = 'teams'
            ORDER BY ordinal_position
        """)
        
        columns = cursor.fetchall()
        print("Teams table structure:")
        for column in columns:
            print(f"  {column[0]}: {column[1]} (nullable: {column[2]})")
        
        conn.close()
        print("\nTeams table modification completed successfully!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    modify_teams_table()