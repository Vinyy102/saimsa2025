import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def check_lawn_tennis_teams():
    app = create_app()
    
    with app.app_context():
        # Check for lawn tennis sports and their teams
        lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis%')).all()
        print("Lawn Tennis teams count:")
        
        for sport in lawn_sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  {sport.name} ({sport.code}): {len(teams)} teams")
            
            # Show first few teams as examples
            if teams:
                print(f"    First 5 teams:")
                for i, team in enumerate(teams[:5]):
                    print(f"      {i+1}. {team.name} ({team.country})")

if __name__ == "__main__":
    check_lawn_tennis_teams()