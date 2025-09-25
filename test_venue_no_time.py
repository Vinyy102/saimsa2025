#!/usr/bin/env python3
"""
Test script to verify that venues are created without set times and match limits
and that matches are generated without time scheduling considerations.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Set up Flask application context
from app import create_app
app = create_app()

with app.app_context():
    from app.services.group_stage_service import GroupStageService
    from app.models import Venue, Match, Team
    from app import db
    from datetime import datetime, time

    def test_venue_creation_without_times():
        """Test that venues can be created without set times and match limits"""
        print("Testing venue creation without set times and match limits...")
        
        # Create a venue without specific times (using default values)
        venue = Venue(
            name="Test Venue No Times",
            location="Test Location",
            capacity=1000,
            matches_per_day=None,  # No limit
            start_time=None,       # No start time
            end_time=None,         # No end time
            is_active=True
        )
        
        db.session.add(venue)
        db.session.commit()
        
        print(f"✓ Created venue: {venue.name}")
        print(f"  - Matches per day: {venue.matches_per_day}")
        print(f"  - Start time: {venue.start_time}")
        print(f"  - End time: {venue.end_time}")
        
        # Clean up
        db.session.delete(venue)
        db.session.commit()
        
        print("✓ Venue cleanup completed")
        return True

    def test_match_generation_without_times():
        """Test that matches are generated without time scheduling considerations"""
        print("\nTesting match generation without time scheduling...")
        
        # Create some test teams
        teams = []
        for i in range(4):
            team = Team(
                name=f"Test Team {i+1}",
                short_name=f"TT{i+1}",
                sport_id=1  # Assuming soccer
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        # Get team IDs
        team_ids = [team.id for team in teams]
        print(f"✓ Created {len(team_ids)} test teams: {[team.name for team in teams]}")
        
        # Generate group stage matches without venues (should not set times)
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],  # No venues provided
                sport_code='soccer'
            )
            
            print(f"✓ Generated {result['fixtures_created']} matches")
            print(f"  - Groups: {result['num_groups']}")
            print(f"  - Group sizes: {result['group_sizes']}")
            
            # Check that matches were created without specific times
            matches = Match.query.filter(Match.stage == 'group').all()
            print(f"✓ Found {len(matches)} group stage matches")
            
            # Verify matches have the minimum datetime (indicating no time set)
            matches_without_times = 0
            for match in matches:
                if match.date == datetime.min:
                    matches_without_times += 1
                    
            print(f"✓ Matches without specific times: {matches_without_times}/{len(matches)}")
            
            if matches_without_times == len(matches):
                print("✓ All matches correctly created without time scheduling!")
                success = True
            else:
                print("✗ Some matches still have time scheduling!")
                success = False
                
            # Clean up matches
            for match in matches:
                db.session.delete(match)
                
            # Clean up teams
            for team in teams:
                db.session.delete(team)
                
            db.session.commit()
            print("✓ Cleanup completed")
            
            return success
            
        except Exception as e:
            print(f"✗ Error occurred: {e}")
            import traceback
            traceback.print_exc()
            return False

    def test_venue_with_default_times():
        """Test that venues can be created with default time values that effectively disable scheduling constraints"""
        print("\nTesting venue creation with default time values...")
        
        # Create a venue with default times that cover the entire day
        # This effectively disables time constraints while still having values
        venue = Venue(
            name="Test Venue Default Times",
            location="Test Location",
            capacity=1000,
            matches_per_day=999,  # Very high limit
            start_time=time(0, 0),   # Midnight
            end_time=time(23, 59),   # End of day
            is_active=True
        )
        
        db.session.add(venue)
        db.session.commit()
        
        print(f"✓ Created venue: {venue.name}")
        print(f"  - Matches per day: {venue.matches_per_day}")
        print(f"  - Start time: {venue.start_time}")
        print(f"  - End time: {venue.end_time}")
        
        # Clean up
        db.session.delete(venue)
        db.session.commit()
        
        print("✓ Venue cleanup completed")
        return True

    if __name__ == "__main__":
        print("VENUE AND MATCH GENERATION TEST")
        print("=" * 50)
        
        try:
            test1 = test_venue_creation_without_times()
            test2 = test_match_generation_without_times()
            test3 = test_venue_with_default_times()
            
            if test1 and test2 and test3:
                print("\n🎉 ALL TESTS PASSED!")
                print("Venues can be created without set times and match limits")
                print("Matches are generated without time scheduling considerations")
            else:
                print("\n❌ SOME TESTS FAILED!")
                
        except Exception as e:
            print(f"\n❌ ERROR IN TEST EXECUTION: {e}")
            import traceback
            traceback.print_exc()
        