"""
Migration script to add country and municipality columns to teams table
"""
import sqlite3
import os

def add_missing_columns():
    try:
        # Look for database in instance folder first, then in app folder
        possible_paths = [
            os.path.join(os.path.dirname(__file__), 'instance', 'site.db'),
            os.path.join(os.path.dirname(__file__), 'app', 'site.db'),
            os.path.join(os.path.dirname(__file__), 'site.db')
        ]
        
        db_path = None
        for path in possible_paths:
            if os.path.exists(path):
                db_path = path
                break
                
        if not db_path:
            print("Database file not found in any expected location")
            return
            
        print(f"Updating database at: {db_path}")
        
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if country column already exists
        cursor.execute("PRAGMA table_info(teams)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'country' not in columns:
            print("Adding country column to teams table...")
            cursor.execute("ALTER TABLE teams ADD COLUMN country TEXT")
            print("Country column added successfully!")
        else:
            print("Country column already exists!")
            
        # Check if municipality column already exists
        if 'municipality' not in columns:
            print("Adding municipality column to teams table...")
            cursor.execute("ALTER TABLE teams ADD COLUMN municipality TEXT")
            print("Municipality column added successfully!")
        else:
            print("Municipality column already exists!")
        
        conn.commit()
        conn.close()
        print("Migration completed successfully!")
        
    except Exception as e:
        print(f"Error adding columns: {e}")

if __name__ == "__main__":
    add_missing_columns()