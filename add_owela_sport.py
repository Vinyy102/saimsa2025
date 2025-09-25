import sqlite3
import os

def add_owela_sport():
    # Connect to the database
    db_path = os.path.join(os.path.dirname(__file__), 'app', 'site.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if owela sport already exists
    cursor.execute("SELECT id FROM sports WHERE code = ?", ('owela',))
    existing = cursor.fetchone()
    
    if existing:
        print("Owela sport already exists in the database.")
        conn.close()
        return
    
    # Insert owela sport
    cursor.execute(
        "INSERT INTO sports (name, code, description) VALUES (?, ?, ?)",
        ('Owela', 'owela', 'Traditional African board game')
    )
    
    conn.commit()
    print("Successfully added Owela sport to the database.")
    
    # Print all sports to confirm
    cursor.execute("SELECT id, name, code FROM sports ORDER BY name")
    sports = cursor.fetchall()
    print(f"\nCurrent sports in database ({len(sports)} total):")
    for sport in sports:
        print(f"- {sport[1]} (code: {sport[2]})")
    
    conn.close()

if __name__ == "__main__":
    add_owela_sport()