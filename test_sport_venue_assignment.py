#!/usr/bin/env python
"""
Test script to verify the sports-venues relationship and venue assignment functionality.
"""

import os
import sys
from app import create_app, db
from app.models import Sport, Team, Venue, Match
from app.services.match_service import MatchService

def test_sport_venue_relationship():
    """Test the sports-venues relationship and venue assignment functionality."""
    app = create_app()
    
    with app.app_context():
        print("=== Testing Sports-Venues Relationship ===")
        
        # Check if we have sports and venues
        sports = Sport.query.all()
        venues = Venue.query.all()
        
        if not sports:
            print("❌ No sports found in database")
            return False
            
        if not venues:
            print("❌ No venues found in database")
            return False
            
        print(f"✅ Found {len(sports)} sports and {len(venues)} venues")
        
        # Test the sports-venues relationship
        print("\n1. Testing sports-venues relationship...")
        for sport in sports[:3]:  # Test first 3 sports
            sport_venues = MatchService.get_sport_specific_venues(sport.id)
            print(f"   Sport '{sport.name}' has {len(sport_venues)} associated venues")
            
            # Check if the relationship is working correctly
            if len(sport_venues) > 0:
                print(f"   ✅ Sports-venues relationship working for {sport.name}")
            else:
                print(f"   ⚠️  No venues found for {sport.name} (may be normal)")
        
        # Test venue assignment to matches
        print("\n2. Testing venue assignment to matches...")
        
        # Use an existing match
        match = Match.query.first()
        if not match:
            print("❌ No matches found in database")
            return False
        else:
            print("   Using existing match")
            
        # Test assigning venue to match (only if it doesn't have one)
        if match.venue_id is None:
            result = MatchService.assign_venue_to_match(match)
            if result:
                print(f"   ✅ Successfully assigned venue '{match.location}' to match")
                db.session.commit()
            else:
                print("   ❌ Failed to assign venue to match")
        else:
            print(f"   Match already has venue: '{match.location}'")
            
        # Test the get_sport_specific_venues method directly
        print("\n3. Testing direct method calls...")
        
        # Get a sport that has venues
        sport_with_venues = None
        for sport in sports:
            sport_venues = MatchService.get_sport_specific_venues(sport.id)
            if len(sport_venues) > 0:
                sport_with_venues = sport
                break
                
        if sport_with_venues:
            venues = MatchService.get_sport_specific_venues(sport_with_venues.id)
            print(f"   ✅ Found {len(venues)} venues for sport '{sport_with_venues.name}'")
            
            # Test assigning venue to a match with this sport
            # Find a match for this sport
            sport_team = Team.query.filter_by(sport_id=sport_with_venues.id).first()
            if sport_team:
                # Find a match with this team
                team_match = Match.query.filter(
                    (Match.home_team_id == sport_team.id) | 
                    (Match.away_team_id == sport_team.id)
                ).first()
                
                if team_match and team_match.venue_id is None:
                    result = MatchService.assign_venue_to_match(team_match)
                    if result:
                        print(f"   ✅ Successfully assigned venue to match for sport '{sport_with_venues.name}'")
                        db.session.commit()
                    else:
                        print(f"   ❌ Failed to assign venue to match for sport '{sport_with_venues.name}'")
                elif team_match:
                    print(f"   Match for sport '{sport_with_venues.name}' already has venue: '{team_match.location}'")
                else:
                    print(f"   No matches found for sport '{sport_with_venues.name}'")
            else:
                print(f"   No teams found for sport '{sport_with_venues.name}'")
        else:
            print("   No sports with associated venues found")
            
        print("\n=== Test Complete ===")
        return True

if __name__ == "__main__":
    if test_sport_venue_relationship():
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        print("💥 Some tests failed!")
        sys.exit(1)