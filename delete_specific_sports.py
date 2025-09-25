#!/usr/bin/env python3
"""
Script to delete specific sports from the database without interactive input.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Team, Tournament, Match

def delete_specific_sports(sport_codes):
    """Delete specific sports by their codes"""
    app = create_app()
    
    with app.app_context():
        print("Deleting specified sports:")
        print("=" * 40)
        
        deleted_count = 0
        for code in sport_codes:
            sport = Sport.query.filter_by(code=code).first()
            if sport:
                try:
                    print(f"Deleting {sport.name} ({sport.code}) and associated records...")
                    
                    # Get tournament IDs for this sport
                    tournament_ids = [t.id for t in Tournament.query.filter_by(sport_id=sport.id).all()]
                    
                    if tournament_ids:
                        # Delete matches for all tournaments of this sport
                        Match.query.filter(Match.tournament_id.in_(tournament_ids)).delete(synchronize_session=False)
                        
                        # Delete tournament-team associations first
                        from app.models import tournament_teams
                        db.session.execute(tournament_teams.delete().where(tournament_teams.c.tournament_id.in_(tournament_ids)))
                    
                    # Delete associated tournaments
                    Tournament.query.filter_by(sport_id=sport.id).delete(synchronize_session=False)
                    
                    # Delete associated teams
                    Team.query.filter_by(sport_id=sport.id).delete(synchronize_session=False)
                    
                    # Delete the sport
                    db.session.delete(sport)
                    db.session.commit()
                    print(f"✓ Deleted: {sport.name} ({sport.code}) and all associated records")
                    deleted_count += 1
                except Exception as e:
                    db.session.rollback()
                    print(f"✗ Failed to delete {sport.name}: {e}")
            else:
                print(f"Sport with code '{code}' not found")
        
        print(f"\nTotal sports deleted: {deleted_count}")
        return deleted_count

if __name__ == "__main__":
    # Example: Delete test sports
    # You can modify this list to delete different sports
    sports_to_delete = ['test', 'test2']
    
    if len(sys.argv) > 1:
        # If command line arguments are provided, use them instead
        sports_to_delete = sys.argv[1:]
    
    print(f"Sports to delete: {sports_to_delete}")
    delete_specific_sports(sports_to_delete)
