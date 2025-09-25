import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def add_teams():
    app = create_app()
    
    with app.app_context():
        # Get Ring Board sport
        ring_board_sport = Sport.query.filter_by(code='ring_board').first()
        if not ring_board_sport:
            print("Ring Board sport not found")
            return
        
        # Get Owela sport
        owela_sport = Sport.query.filter_by(code='owela').first()
        if not owela_sport:
            print("Owela sport not found")
            return
        
        # Add 9 teams to Ring Board
        ring_board_team_names = [
            "Ring Masters", "Circle Seekers", "Board Breakers", "Loop Legends", 
            "Round Riders", "Circular Champions", "Ring Raiders", "Disc Dynamos", 
            "Orb Olympians"
        ]
        
        ring_board_coaches = [
            "Coach Alpha", "Coach Beta", "Coach Gamma", "Coach Delta",
            "Coach Epsilon", "Coach Zeta", "Coach Eta", "Coach Theta",
            "Coach Iota"
        ]
        
        ring_board_teams_added = 0
        for i, team_name in enumerate(ring_board_team_names):
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_name, sport_id=ring_board_sport.id).first()
            if not existing_team:
                team = Team(
                    name=team_name,
                    coach=ring_board_coaches[i] if i < len(ring_board_coaches) else "Coach",
                    sport_id=ring_board_sport.id
                )
                db.session.add(team)
                ring_board_teams_added += 1
        
        # Add 7 teams to Owela
        owela_team_names = [
            "Stone Strategists", "Board Builders", "Seed Savers", "Game Guardians",
            "African Avengers", "Traditional Titans", "Heritage Heroes"
        ]
        
        owela_coaches = [
            "Coach One", "Coach Two", "Coach Three", "Coach Four",
            "Coach Five", "Coach Six", "Coach Seven"
        ]
        
        owela_teams_added = 0
        for i, team_name in enumerate(owela_team_names):
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_name, sport_id=owela_sport.id).first()
            if not existing_team:
                team = Team(
                    name=team_name,
                    coach=owela_coaches[i] if i < len(owela_coaches) else "Coach",
                    sport_id=owela_sport.id
                )
                db.session.add(team)
                owela_teams_added += 1
        
        db.session.commit()
        
        print(f"Added {ring_board_teams_added} teams to Ring Board sport")
        print(f"Added {owela_teams_added} teams to Owela sport")
        
        # Verify the additions
        ring_board_teams = Team.query.filter_by(sport_id=ring_board_sport.id).all()
        owela_teams = Team.query.filter_by(sport_id=owela_sport.id).all()
        
        print(f"\nRing Board now has {len(ring_board_teams)} teams:")
        for team in ring_board_teams:
            print(f"  - {team.name} (Coach: {team.coach})")
        
        print(f"\nOwela now has {len(owela_teams)} teams:")
        for team in owela_teams:
            print(f"  - {team.name} (Coach: {team.coach})")

if __name__ == "__main__":
    add_teams()