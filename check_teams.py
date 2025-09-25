import sys
import os
from collections import defaultdict

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Team

app = create_app()

with app.app_context():
    # Check teams for soccer, snooker, snooker (doubles), and netball
    sports_to_check = ['soccer', 'snooker', 'snooker_doubles', 'netball']
    
    for sport_code in sports_to_check:
        sport = Sport.query.filter_by(code=sport_code).first()
        if sport:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"{sport.name}: {len(teams)} teams")
            
            # Show country distribution
            country_counts = defaultdict(int)
            for team in teams:
                country_counts[team.country] += 1
            
            print(f"  Countries: {dict(country_counts)}")
        else:
            print(f"Sport with code '{sport_code}' not found")