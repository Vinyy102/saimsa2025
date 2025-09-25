import sys
import os

# Add the parent directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Now we can import and run
from app import create_app
from app.models import db, Sport, Team

def main():
    app = create_app()
    
    with app.app_context():
        # Create tables
        db.create_all()
        
        # Check existing data
        sports = Sport.query.all()
        teams = Team.query.all()
        
        print(f"Database initialized with {len(sports)} sports and {len(teams)} teams")
        
        # If no sports, create defaults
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
            sports = Sport.query.all()
            print(f"Created {len(sports)} sports")
        
        # If no teams, create sample teams
        if len(teams) == 0:
            print("Creating sample teams...")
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
            teams = Team.query.all()
            print(f"Created {len(teams)} teams")
        
        # Print summary
        print("\nDatabase Summary:")
        print(f"Sports: {len(sports)}")
        print(f"Teams: {len(teams)}")
        
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  {sport.name}: {len(sport_teams)} teams")

if __name__ == "__main__":
    main()