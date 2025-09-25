import sqlite3
import os

def check_all_sports():
    # Connect to the database
    db_path = os.path.join(os.path.dirname(__file__), 'app', 'site.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Print all sports
    cursor.execute("SELECT id, name, code, description FROM sports ORDER BY name")
    sports = cursor.fetchall()
    print(f"Current sports in database ({len(sports)} total):")
    for sport in sports:
        print(f"- {sport[1]} (code: {sport[2]}) - {sport[3]}")
    
    conn.close()

if __name__ == "__main__":
    check_all_sports()