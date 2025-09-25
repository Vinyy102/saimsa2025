import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Test the specific query that was failing
    query = """SELECT venues.id AS venues_id, venues.name AS venues_name, venues.location AS venues_location, 
               venues.capacity AS venues_capacity, venues.matches_per_day AS venues_matches_per_day, 
               venues.start_time AS venues_start_time, venues.end_time AS venues_end_time, 
               venues.is_active AS venues_is_active, venues.created_at AS venues_created_at, 
               venues.created_by_id AS venues_created_by_id, venues.sport_id AS venues_sport_id 
               FROM venues JOIN sports ON sports.id = venues.sport_id ORDER BY venues.name"""
    
    cursor.execute(query)
    rows = cursor.fetchall()
    print(f'Successfully executed the failing query, retrieved {len(rows)} rows')
    
    # Print first row if exists
    if rows:
        print('First row:', rows[0])
    
    conn.close()
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()