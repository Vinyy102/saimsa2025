import psycopg2
from config import Config

try:
    conn = psycopg2.connect(Config.SQLALCHEMY_DATABASE_URI)
    cursor = conn.cursor()
    
    # Test the specific query that was failing
    query = """SELECT tournaments.id AS tournaments_id, 
                      tournaments.name AS tournaments_name, 
                      tournaments.description AS tournaments_description, 
                      tournaments.sport_id AS tournaments_sport_id, 
                      tournaments.start_date AS tournaments_start_date, 
                      tournaments.end_date AS tournaments_end_date, 
                      tournaments.registration_deadline AS tournaments_registration_deadline, 
                      tournaments.status AS tournaments_status, 
                      tournaments.max_teams AS tournaments_max_teams, 
                      tournaments.min_teams AS tournaments_min_teams, 
                      tournaments.group_stage_enabled AS tournaments_group_stage_enabled, 
                      tournaments.knockout_stage_enabled AS tournaments_knockout_stage_enabled, 
                      tournaments.third_place_match AS tournaments_third_place_match, 
                      tournaments.is_finished AS tournaments_is_finished, 
                      tournaments.is_deleted AS tournaments_is_deleted, 
                      tournaments.created_at AS tournaments_created_at, 
                      tournaments.created_by_id AS tournaments_created_by_id 
               FROM tournaments 
               WHERE tournaments.is_deleted = false"""
    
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