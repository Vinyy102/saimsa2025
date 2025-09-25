from app import db, create_app
from sqlalchemy import text

app = create_app()

with app.app_context():
    try:
        result = db.session.execute(text('SELECT COUNT(*) FROM teams'))
        count = result.fetchone()[0]
        print('Teams count:', count)
        
        # Test the specific query that was failing
        result = db.session.execute(text("SELECT teams.id AS teams_id, teams.name AS teams_name, teams.coach AS teams_coach, teams.sport_id AS teams_sport_id, teams.country AS teams_country, teams.municipality AS teams_municipality, teams.created_at AS teams_created_at FROM teams JOIN sports ON sports.id = teams.sport_id"))
        rows = result.fetchall()
        print(f'Successfully executed join query, retrieved {len(rows)} rows')
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()