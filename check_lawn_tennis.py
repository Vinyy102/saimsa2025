import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport

def check_lawn_tennis_sports():
    app = create_app()
    
    with app.app_context():
        # Check for lawn tennis sports
        lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis%')).all()
        print("Lawn Tennis sports in database:")
        for sport in lawn_sports:
            print(f"  {sport.name} ({sport.code})")
        
        # Also check for any tennis-related sports
        tennis_sports = Sport.query.filter(Sport.name.like('%Tennis%')).all()
        print("\nAll Tennis-related sports in database:")
        for sport in tennis_sports:
            print(f"  {sport.name} ({sport.code})")

if __name__ == "__main__":
    check_lawn_tennis_sports()