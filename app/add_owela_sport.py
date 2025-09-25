import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from __init__ import create_app
from models import db, Sport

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
        sports = Sport.query.all()
        print(f"\nCurrent sports in database ({len(sports)} total):")
        for sport in sports:
            print(f"- {sport.name} (code: {sport.code})")

if __name__ == "__main__":
    add_owela_sport()