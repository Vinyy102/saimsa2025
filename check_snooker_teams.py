import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import Sport, Team

def check_snooker_teams():
    app = create_app()
    
    with app.app_context():
        # Check team counts for snooker sports
        sports_to_check = ['snooker', 'snooker_doubles']
        
        for sport_code in sports_to_check:
            sport = Sport.query.filter_by(code=sport_code).first()
            if sport:
                teams = Team.query.filter_by(sport_id=sport.id).all()
                print(f"{sport.name}: {len(teams)} teams")
                
                # Show country distribution
                country_counts = {}
                for team in teams:
                    country = team.country
                    if country in country_counts:
                        country_counts[country] += 1
                    else:
                        country_counts[country] = 1
                
                print(f"  Countries: {country_counts}")
            else:
                print(f"Sport with code '{sport_code}' not found")

if __name__ == "__main__":
    check_snooker_teams()