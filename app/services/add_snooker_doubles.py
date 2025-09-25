"""
Script to add Snooker (Doubles) to the SAIMSA database
"""

import sys
import os

# Add the parent directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Now we can import the app and models
from app import create_app
from app.models import Sport, db

def add_snooker_doubles():
    # Create the Flask app
    app = create_app()
    
    # Define the new sport to add
    new_sport = ('snooker_doubles', 'Snooker (Doubles)', 'Snooker doubles game')
    
    # Add sport within the app context
    with app.app_context():
        # Check if the sport already exists
        existing_sport = Sport.query.filter_by(code=new_sport[0]).first()
        
        if existing_sport:
            print(f"Sport '{new_sport[1]}' already exists in the database.")
        else:
            # Add the new sport
            sport = Sport(code=new_sport[0], name=new_sport[1], description=new_sport[2])
            db.session.add(sport)
            db.session.commit()
            print(f"Successfully added sport: {new_sport[1]} (Code: {new_sport[0]})")

if __name__ == "__main__":
    add_snooker_doubles()