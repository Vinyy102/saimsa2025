from app import create_app, db
from app.models import Tournament, Match, Team

app = create_app()

with app.app_context():
    print("=== Database Summary ===")
    tournaments = Tournament.query.all()
    matches = Match.query.all()
    teams = Team.query.all()
    
    print(f"Total Tournaments: {len(tournaments)}")
    print(f"Total Matches: {len(matches)}")
    print(f"Total Teams: {len(teams)}")
    
    print("\n=== Tournament Details ===")
    for tournament in tournaments:
        print(f"ID: {tournament.id}")
        print(f"Name: {tournament.name}")
        print(f"Sport: {tournament.sport.name if tournament.sport else 'None'}")
        print(f"Status: {tournament.status}")
        print(f"Teams Count: {len(tournament.teams)}")
        print(f"Matches Count: {len(tournament.matches)}")
        print("---")
        
    print("\n=== Match Details ===")
    for match in matches[:10]:  # Show first 10 matches
        print(f"Match ID: {match.id}")
        print(f"Tournament ID: {match.tournament_id}")
        print(f"Home Team: {match.home_team.name if match.home_team else 'None'}")
        print(f"Away Team: {match.away_team.name if match.away_team else 'None'}")
        print(f"Stage: {match.stage}")
        print(f"Status: {match.status}")
        print("---")