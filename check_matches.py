import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Match

app = create_app()

with app.app_context():
    matches = Match.query.filter(Match.group_name.like('%Group%')).all()
    print(f'Total group matches created: {len(matches)}')
    
    # Check lawn tennis matches specifically
    lawn_tennis_matches = Match.query.filter(
        Match.group_name.like('%Group%'),
        Match.tournament_id.in_([843, 844, 845])  # The IDs of our new tournaments
    ).all()
    print(f'Lawn tennis group matches: {len(lawn_tennis_matches)}')