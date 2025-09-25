from app import create_app, db
from app.models import Team, Sport

app = create_app()

with app.app_context():
    # Count total teams
    total_teams = Team.query.count()
    print(f"Total teams in database: {total_teams}")
    
    # Show all teams
    teams = Team.query.all()
    print("\nAll teams in database:")
    for team in teams:
        print(f"- {team.name} (Sport: {team.sport.name}, Coach: {team.coach}, Municipality: {team.municipality})")