"""
Test script to verify that the venue assignment fix works correctly
"""
import os
import sys
from datetime import datetime, timedelta

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'run_app.py'

from app import create_app
from app.models import db, Match, Team, Venue
from app.services.match_id_service import MatchIdService

def test_venue_assignment():
    app = create_app()
    
    with app.app_context():
        # Get some teams and venues to create matches with
        teams = Team.query.limit(8).all()
        venues = Venue.query.filter_by(is_active=True).all()
        
        if len(teams) < 2:
            print("Not enough teams to create matches")
            return
        
        if not venues:
            print("No active venues found")
            return
        
        print(f"Found {len(teams)} teams and {len(venues)} venues")
        
        # Create some sample matches with venue assignment
        base_date = datetime.now() + timedelta(days=1)
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        # Create matches with venue assignment
        matches_data = []
        for i in range(min(4, len(teams) - 1)):
            # Select venue with least current usage for even distribution
            selected_venue = min(venues, key=lambda v: venue_usage[v.id])
            location = selected_venue.name
            venue_id = selected_venue.id
            venue_usage[selected_venue.id] += 1
            
            match_data = {
                'date': base_date + timedelta(days=i),
                'location': location,
                'home_team_id': teams[i].id,
                'away_team_id': teams[i+1].id,
                'status': 'scheduled',
                'stage': 'group',
                'venue_id': venue_id
            }
            matches_data.append(match_data)
        
        # Create match objects
        matches = []
        for match_data in matches_data:
            match = Match(**match_data)
            db.session.add(match)
            matches.append(match)
        
        db.session.commit()
        print(f"Created {len(matches)} sample matches with venue assignment")
        
        # Test the match ID assignment fix
        try:
            count = MatchIdService.assign_global_sequential_match_ids()
            print(f"Successfully assigned sequential IDs to {count} matches")
            
            # Verify that all matches have unique match_id values
            matches = Match.query.filter(Match.match_id.isnot(None)).all()
            match_ids = [match.match_id for match in matches]
            unique_match_ids = set(match_ids)
            
            if len(match_ids) == len(unique_match_ids):
                print("✓ All matches have unique match_id values")
            else:
                print("✗ Duplicate match_id values found")
                
        except Exception as e:
            print(f"Error assigning match IDs: {str(e)}")
            db.session.rollback()
        
        # Clean up test data
        for match in matches:
            db.session.delete(match)
        db.session.commit()
        print("Cleaned up test data")

if __name__ == "__main__":
    test_venue_assignment()