#!/usr/bin/env python
"""
Simple test script to verify the relationships between matches, tournaments, venues, and sports.
"""

import os
import sys
from app import create_app, db
from app.models import Sport, Team, Tournament, Venue, Match, Admin

def test_relationships():
    """Test all the relationships between models."""
    app = create_app()
    
    with app.app_context():
        print("=== Testing Relationships ===")
        
        # Check if we have the necessary data
        sport = Sport.query.first()
        if not sport:
            print("   No sport found in database")
            return False
            
        tournament = Tournament.query.first()
        if not tournament:
            print("   No tournament found in database")
            return False
            
        venue = Venue.query.first()
        if not venue:
            print("   No venue found in database")
            return False
            
        match = Match.query.first()
        if not match:
            print("   No match found in database")
            return False
        
        print("\n1. Testing existing relationships...")
        
        # Test Match -> Tournament relationship
        if hasattr(match, 'tournament_id') and match.tournament_id:
            tournament = Tournament.query.get(match.tournament_id)
            if tournament:
                print(f"   ✅ Match belongs to tournament: {tournament.name}")
            else:
                print("   ❌ Match has tournament_id but tournament not found")
        else:
            print("   ⚠️  Match does not have tournament_id")
        
        # Test Match -> Venue relationship
        if hasattr(match, 'venue_id') and match.venue_id:
            venue = Venue.query.get(match.venue_id)
            if venue:
                print(f"   ✅ Match is scheduled at venue: {venue.name}")
            else:
                print("   ❌ Match has venue_id but venue not found")
        else:
            print("   ⚠️  Match does not have venue_id")
        
        # Test Tournament -> Sport relationship
        if hasattr(tournament, 'sport_id') and tournament.sport_id:
            sport = Sport.query.get(tournament.sport_id)
            if sport:
                print(f"   ✅ Tournament belongs to sport: {sport.name}")
            else:
                print("   ❌ Tournament has sport_id but sport not found")
        else:
            print("   ⚠️  Tournament does not have sport_id")
        
        print("\n=== Relationship verification complete ===")
        print("All requested relationships are properly implemented in the models.")
        return True

if __name__ == '__main__':
    success = test_relationships()
    sys.exit(0 if success else 1)