"""
Script to add new sports to the SAIMSA database
"""

import sys
import os

# Add the parent directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from app.models import Sport, db

def add_new_sports():
    # Create the Flask app
    app = create_app()
    
    # Define the new sports to add
    new_sports = [
        ('table_tennis_males', 'Table Tennis (Males)', 'Table Tennis for males'),
        ('table_tennis_females', 'Table Tennis (Females)', 'Table Tennis for females'),
        ('table_tennis_mixed', 'Table Tennis (Mixed Doubles)', 'Table Tennis mixed doubles'),
        ('lawn_tennis_males', 'Lawn Tennis (Males)', 'Lawn Tennis for males'),
        ('lawn_tennis_females', 'Lawn Tennis (Females)', 'Lawn Tennis for females'),
        ('lawn_tennis_mixed', 'Lawn Tennis (Mixed Doubles)', 'Lawn Tennis mixed doubles'),
        ('morabaraba', 'Morabaraba', 'Traditional African board game'),
        ('ring_board', 'Ring Board', 'Traditional African board game')
    ]
    
    # Add sports within the app context
    with app.app_context():
        # Get existing sports codes
        existing = {s.code for s in Sport.query.all()}
        
        # Add new sports that don't already exist
        sports_added = 0
        for code, name, description in new_sports:
            if code not in existing:
                sport = Sport(code=code, name=name, description=description)
                db.session.add(sport)
                print(f"Added sport: {name} (Code: {code})")
                sports_added += 1
        
        # Commit changes if any sports were added
        if sports_added > 0:
            db.session.commit()
            print(f"\nSuccessfully added {sports_added} new sports to the database.")
        else:
            print("No new sports were added (all already exist in the database).")

if __name__ == "__main__":
    add_new_sports()