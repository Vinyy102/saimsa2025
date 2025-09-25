"""
Script to check columns in teams table
"""
import sqlite3
import os

def check_teams_columns():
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
            
        print(f"Checking database at: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check columns in teams table
        cursor.execute("PRAGMA table_info(teams)")
        columns = cursor.fetchall()
        
        print("Columns in teams table:")
        for column in columns:
            print(f"- {column[1]} ({column[2]})")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking teams columns: {e}")

if __name__ == "__main__":
    check_teams_columns()