"""
Script to check the schema of the teams table
"""
import sqlite3
import os

def check_teams_schema():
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
        
        # Check table schema
        cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='teams'")
        schema = cursor.fetchone()
        
        if schema:
            print("Teams table schema:")
            print(schema[0])
        else:
            print("Teams table not found")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking teams schema: {e}")

if __name__ == "__main__":
    check_teams_schema()