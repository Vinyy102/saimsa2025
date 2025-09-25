import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'run_app.py'

from app import create_app
from app.models import db, Sport, Team

def init_database():
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if we have sports
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        
        if len(sports) == 0:
            print("Creating default sports...")
            default_sports = [
                ('soccer', 'Soccer', 'Association football'),
                ('netball', 'Netball', 'Netball sport'),
                ('volleyball', 'Volleyball', 'Volleyball sport'),
                ('darts', 'Darts', 'Darts game'),
                ('snooker', 'Snooker', 'Snooker game'),
            ]
            for code, name, description in default_sports:
                sport = Sport(code=code, name=name, description=description)
                db.session.add(sport)
            db.session.commit()
            print("Created default sports")
            sports = Sport.query.all()
        
        # Check if we have teams
        teams = Team.query.all()
        print(f"Found {len(teams)} teams in database")
        
        if len(teams) == 0:
            print("Creating sample teams...")
            # Create some sample teams for each sport
            for sport in sports:
                sample_teams = [
                    f"{sport.name} Team 1",
                    f"{sport.name} Team 2", 
                    f"{sport.name} Team 3",
                    f"{sport.name} Team 4"
                ]
                for team_name in sample_teams:
                    team = Team(name=team_name, coach=f"Coach {team_name}", sport_id=sport.id)
                    db.session.add(team)
            db.session.commit()
            print("Created sample teams")
            teams = Team.query.all()
            print(f"Now have {len(teams)} teams in database")
        
        # Print summary
        print("\nDatabase Summary:")
        print(f"Sports: {len(sports)}")
        print(f"Teams: {len(teams)}")
        
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  {sport.name}: {len(sport_teams)} teams")

if __name__ == "__main__":
    init_database()