from app import create_app
from app.models import Tournament

app = create_app()

with app.app_context():
    try:
        # Test the specific query that was failing
        tournaments = Tournament.query.filter_by(is_deleted=False).all()
        print(f'Successfully executed tournament query, retrieved {len(tournaments)} tournaments')
        
        # Print first few tournaments
        for tournament in tournaments[:3]:
            print(f"Tournament: {tournament.name}, Status: {tournament.status}")
            
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()