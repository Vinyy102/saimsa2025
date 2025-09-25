from app import create_app
from app.models import Team, Sport

app = create_app()

with app.app_context():
    print('Testing database connection...')
    try:
        teams = Team.query.join(Sport).all()
        print(f'Successfully retrieved {len(teams)} teams')
        for team in teams[:5]:  # Print first 5 teams
            print(f'Team: {team.name}, Sport: {team.sport.name if team.sport else "None"}')
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()