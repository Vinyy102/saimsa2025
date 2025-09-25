"""
Simple script to initialize database tables
"""
import sqlite3

def init_tables():
    try:
        # Connect to the database
        conn = sqlite3.connect('site.db')
        cursor = conn.cursor()
        
        # Create tables if they don't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                code TEXT UNIQUE NOT NULL,
                description TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                coach TEXT,
                sport_id INTEGER NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATETIME NOT NULL,
                location TEXT,
                home_team_id INTEGER NOT NULL,
                away_team_id INTEGER NOT NULL,
                home_score INTEGER,
                away_score INTEGER,
                status TEXT DEFAULT 'scheduled',
                stage TEXT,
                group_name TEXT,
                round_number INTEGER,
                match_day TEXT,
                is_knockout BOOLEAN DEFAULT FALSE,
                bracket_position TEXT,
                is_third_place BOOLEAN DEFAULT FALSE,
                venue_id INTEGER,
                tournament_id INTEGER,
                match_id INTEGER,
                CHECK (home_team_id != away_team_id)
            )
        """)
        
        # Add the venues table with start_time and end_time columns
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS venues (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location TEXT,
                capacity INTEGER,
                is_active BOOLEAN DEFAULT TRUE,
                created_at DATETIME,
                created_by_id INTEGER,
                sport_id INTEGER NOT NULL,
                start_time TEXT,
                end_time TEXT
            )
        """)
        
        conn.commit()
        print("Database tables initialized successfully!")
        
        # Insert some sample sports if none exist
        cursor.execute("SELECT COUNT(*) FROM sports")
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.execute("INSERT INTO sports (name, code, description) VALUES (?, ?, ?)", 
                          ("Soccer", "soccer", "Association football"))
            cursor.execute("INSERT INTO sports (name, code, description) VALUES (?, ?, ?)", 
                          ("Netball", "netball", "Netball sport"))
            conn.commit()
            print("Added sample sports")
        
        # Insert some sample teams if none exist
        cursor.execute("SELECT COUNT(*) FROM teams")
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.execute("INSERT INTO teams (name, coach, sport_id) VALUES (?, ?, ?)", 
                          ("Team A", "Coach A", 1))
            cursor.execute("INSERT INTO teams (name, coach, sport_id) VALUES (?, ?, ?)", 
                          ("Team B", "Coach B", 1))
            cursor.execute("INSERT INTO teams (name, coach, sport_id) VALUES (?, ?, ?)", 
                          ("Team C", "Coach C", 2))
            cursor.execute("INSERT INTO teams (name, coach, sport_id) VALUES (?, ?, ?)", 
                          ("Team D", "Coach D", 2))
            conn.commit()
            print("Added sample teams")
        
        conn.close()
        
    except Exception as e:
        print(f"Error initializing tables: {e}")

if __name__ == "__main__":
    init_tables()