import sqlite3
import os

def remove_tug_of_war():
    # Connect to the database
    db_path = os.path.join(os.path.dirname(__file__), 'app', 'site.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if tug of war sport exists
    cursor.execute("SELECT id FROM sports WHERE code = ?", ('tug_of_war',))
    existing = cursor.fetchone()
    
    if existing:
        sport_id = existing[0]
        print(f"Tug of War sport found with ID: {sport_id}")
        
        # First, we need to delete any related teams to avoid foreign key constraint issues
        cursor.execute("DELETE FROM teams WHERE sport_id = ?", (sport_id,))
        teams_deleted = cursor.rowcount
        print(f"Deleted {teams_deleted} teams associated with Tug of War")
        
        # Now delete the sport itself
        cursor.execute("DELETE FROM sports WHERE id = ?", (sport_id,))
        conn.commit()
        print("Successfully removed Tug of War sport from the database.")
    else:
        print("Tug of War sport not found in the database.")
    
    # Print all sports to confirm
    cursor.execute("SELECT id, name, code FROM sports ORDER BY name")
    sports = cursor.fetchall()
    print(f"\nCurrent sports in database ({len(sports)} total):")
    for sport in sports:
        print(f"- {sport[1]} (code: {sport[2]})")
    
    conn.close()

if __name__ == "__main__":
    remove_tug_of_war()