import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport

def add_owela_sport():
    app = create_app()
    
    with app.app_context():
        # Check if owela sport already exists
        existing_owela = Sport.query.filter_by(code='owela').first()
        
        if existing_owela:
            print("Owela sport already exists in the database.")
            return
        
        # Create owela sport
        owela_sport = Sport(
            code='owela',
            name='Owela',
            description='Traditional African board game'
        )
        
        db.session.add(owela_sport)
        db.session.commit()
        
        print("Successfully added Owela sport to the database.")
        
        # Print all sports to confirm
        sports = Sport.query.order_by(Sport.name).all()
        print(f"\nCurrent sports in database ({len(sports)} total):")
        for sport in sports:
            print(f"- {sport.name} (code: {sport.code}) - {sport.description}")

if __name__ == "__main__":
    add_owela_sport()