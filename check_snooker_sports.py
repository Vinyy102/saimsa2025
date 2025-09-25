import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import Sport

def check_snooker_sports():
    app = create_app()
    
    with app.app_context():
        # Check if snooker sports exist
        snooker = Sport.query.filter_by(code='snooker').first()
        print(f"Snooker sport exists: {snooker is not None}")
        if snooker:
            print(f"  ID: {snooker.id}, Name: {snooker.name}")
        
        snooker_doubles = Sport.query.filter_by(code='snooker_doubles').first()
        print(f"Snooker (Doubles) sport exists: {snooker_doubles is not None}")
        if snooker_doubles:
            print(f"  ID: {snooker_doubles.id}, Name: {snooker_doubles.name}")

if __name__ == "__main__":
    check_snooker_sports()