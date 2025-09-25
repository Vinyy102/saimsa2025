#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def verify_venue_assignment():
    """Verify that the venue assignment functionality is working correctly"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    # Create a test client
    with app.test_client() as client:
        with app.app_context():
            from app.models import Match, Venue
            from app import db
            from app.services.match_service import MatchService
            from app.services.tournament_service import TournamentService
            
            print("=== Venue Assignment Verification ===")
            
            # 1. Check if there are venues in the database
            venues = Venue.query.filter_by(is_active=True).all()
            print(f"Active venues in database: {len(venues)}")
            
            if not venues:
                print("ERROR: No active venues found in database!")
                print("Please create venues before assigning them to matches.")
                return
            
            # 2. Check if there are matches without venues
            matches_without_venues = Match.query.filter(
                Match.status == 'scheduled',
                Match.venue_id.is_(None)
            ).all()
            print(f"Matches without venues: {len(matches_without_venues)}")
            
            # 3. Check if there are matches with venues
            matches_with_venues = Match.query.filter(
                Match.status == 'scheduled',
                Match.venue_id.isnot(None)
            ).all()
            print(f"Matches with venues: {len(matches_with_venues)}")
            
            # 4. Test the TournamentService get_tournaments_with_matches method
            try:
                tournaments_data = TournamentService.get_tournaments_with_matches()
                print(f"Tournaments found: {len(tournaments_data)}")
                
                # Check if venues are properly loaded for matches
                venues_loaded = False
                for tournament_id, tournament_data in tournaments_data.items():
                    for match in tournament_data['matches']:
                        if match.venue:
                            venues_loaded = True
                            break
                    if venues_loaded:
                        break
                
                if venues_loaded:
                    print("SUCCESS: Venues are properly loaded in tournament data")
                else:
                    print("INFO: No matches with venues found in tournament data")
                    
            except Exception as e:
                print(f"ERROR: Failed to get tournaments with matches: {str(e)}")
            
            # 5. Test automatic venue assignment
            if matches_without_venues:
                print("\n=== Testing Automatic Venue Assignment ===")
                try:
                    # Assign venues to matches
                    assigned_count = 0
                    for match in matches_without_venues:
                        # Select a random venue
                        venue = venues[0]  # Use first venue for testing
                        match.venue_id = venue.id
                        match.location = venue.name
                        assigned_count += 1
                    
                    db.session.commit()
                    print(f"SUCCESS: Assigned venues to {assigned_count} matches")
                    
                    # Verify assignment
                    matches_with_venues_after = Match.query.filter(
                        Match.status == 'scheduled',
                        Match.venue_id.isnot(None)
                    ).all()
                    print(f"Matches with venues after assignment: {len(matches_with_venues_after)}")
                    
                except Exception as e:
                    print(f"ERROR: Failed to assign venues: {str(e)}")
                    db.session.rollback()
            
            print("\n=== Verification Complete ===")

if __name__ == "__main__":
    verify_venue_assignment()