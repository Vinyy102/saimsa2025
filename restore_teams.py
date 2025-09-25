from app import create_app, db
from app.models import Team, Sport
import random

app = create_app()

# Sample teams data
sample_teams = [
    # Soccer teams
    {"municipality": "Gaborone", "country": "Botswana", "sport_code": "soccer", "team_name": "FC Gaborone", "coach": "John Smith"},
    {"municipality": "Francistown", "country": "Botswana", "sport_code": "soccer", "team_name": "FC Francistown", "coach": "Mike Johnson"},
    {"municipality": "Lobatse", "country": "Botswana", "sport_code": "soccer", "team_name": "Lobatse United", "coach": "Peter Brown"},
    
    # Volleyball teams
    {"municipality": "Gaborone", "country": "Botswana", "sport_code": "volleyball", "team_name": "Gabs Volley", "coach": "Sarah Wilson"},
    {"municipality": "Selebi-Phikwe", "country": "Botswana", "sport_code": "volleyball", "team_name": "Phikwe Spikers", "coach": "Tom Davis"},
    
    # Netball teams
    {"municipality": "Gaborone", "country": "Botswana", "sport_code": "netball", "team_name": "Gabs Queens", "coach": "Lisa Anderson"},
    {"municipality": "Maun", "country": "Botswana", "sport_code": "netball", "team_name": "Maun Stars", "coach": "Emma Thompson"},
    
    # Basketball teams
    {"municipality": "Gaborone", "country": "Botswana", "sport_code": "test_basketball", "team_name": "Gabs Hoopers", "coach": "David Miller"},
    {"municipality": "Kasane", "country": "Botswana", "sport_code": "test_basketball", "team_name": "Kasane Eagles", "coach": "Robert Clark"},
    
    # Tennis teams
    {"municipality": "Gaborone", "country": "Botswana", "sport_code": "lawn_tennis_mix", "team_name": "Gabs Racquets", "coach": "James Wilson"},
    
    # Table Tennis teams
    {"municipality": "Lobatse", "country": "Botswana", "sport_code": "table_tennis_mix", "team_name": "Lobatse Paddlers", "coach": "Karen White"},
]

with app.app_context():
    teams_added = 0
    teams_skipped = 0
    
    for team_data in sample_teams:
        # Get the sport
        sport = Sport.query.filter_by(code=team_data["sport_code"]).first()
        if not sport:
            print(f"Sport {team_data['sport_code']} not found. Skipping.")
            teams_skipped += 1
            continue
            
        # Create full team name
        if team_data["municipality"] and team_data["team_name"]:
            full_team_name = f"{team_data['municipality']} {team_data['team_name']}"
        else:
            full_team_name = team_data["team_name"]
            
        # Check if team already exists
        existing_team = Team.query.filter_by(name=full_team_name, sport_id=sport.id).first()
        if existing_team:
            print(f"Team {full_team_name} already exists in {sport.name}. Skipping.")
            teams_skipped += 1
            continue
            
        # Create the team
        team = Team(
            name=full_team_name,
            coach=team_data["coach"],
            sport_id=sport.id,
            country=team_data["country"],
            municipality=team_data["municipality"]
        )
        
        db.session.add(team)
        teams_added += 1
        print(f"Added team: {full_team_name} to {sport.name}")
        
    # Commit all changes
    db.session.commit()
    
    print(f"\nSuccessfully added {teams_added} teams. Skipped {teams_skipped} teams.")