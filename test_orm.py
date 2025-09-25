from app import create_app
from app.models import Team, Sport

app = create_app()

with app.app_context():
    try:
        # Test the specific query that was failing - using ORM
        teams = Team.query.join(Sport).all()
        print(f'Successfully executed join query, retrieved {len(teams)} teams')
        
        # Print first few teams
        for team in teams[:3]:
            print(f"Team: {team.name}, Sport: {team.sport.name if team.sport else 'None'}")
            
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()