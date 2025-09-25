#!/usr/bin/env python3
"""
Final verification test to ensure matches are generated without time scheduling
"""

import sys
import os
import uuid
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Set up Flask application context
from app import create_app
app = create_app()

with app.app_context():
    from app.services.group_stage_service import GroupStageService
    from app.models import Team, Match
    from app import db
    from datetime import datetime

    def test_match_generation_without_times():
        """Test that matches are generated without time scheduling considerations"""
        print("Testing match generation without time scheduling...")
        
        # Create some test teams (minimum 6 required, we'll create 16 to ensure multiple teams per group)
        # Use UUID to ensure unique names
        unique_id = str(uuid.uuid4())[:8]
        teams = []
        for i in range(16):
            team = Team(
                name=f"Test Team {unique_id}-{i+1}",
                coach=f"Coach {unique_id}-{i+1}",
                sport_id=1  # Assuming soccer
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        # Get team IDs
        team_ids = [team.id for team in teams]
        print(f"✓ Created {len(team_ids)} test teams")
        
        # Generate group stage matches
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],  # No venues provided
                sport_code='soccer'
            )
            
            print(f"✓ Generated {result['fixtures_created']} matches")
            print(f"✓ Created {result['num_groups']} groups with sizes: {result['group_sizes']}")
            
            if result['fixtures_created'] == 0:
                print("❌ FAILURE: No matches were generated!")
                # Clean up teams
                for team in teams:
                    db.session.delete(team)
                db.session.commit()
                print("✓ Cleanup completed")
                return False
            
            # Check that matches were created without specific times
            # Only check matches created in this test run by filtering on team IDs
            team_match_query = Match.query.filter(
                Match.stage == 'group',
                Match.home_team_id.in_(team_ids)
            )
            matches = team_match_query.all()
            print(f"✓ Found {len(matches)} group stage matches for our test teams")
            
            # Verify matches have the minimum datetime (indicating no time set)
            matches_without_times = 0
            for match in matches:
                if match.date == datetime.min:
                    matches_without_times += 1
                    
            print(f"✓ Matches without specific times: {matches_without_times}/{len(matches)}")
            
            if matches_without_times == len(matches):
                print("✅ SUCCESS: All matches correctly created without time scheduling!")
                success = True
            else:
                print("❌ FAILURE: Some matches still have time scheduling!")
                # Let's check what dates are being used
                for i, match in enumerate(matches[:5]):  # Check first 5 matches
                    print(f"  Match {i+1}: date = {match.date}")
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
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            # Clean up any created objects in case of error
            try:
                db.session.rollback()
            except:
                pass
            return False

    if __name__ == "__main__":
        print("FINAL VERIFICATION TEST")
        print("=" * 30)
        
        try:
            success = test_match_generation_without_times()
            
            if success:
                print("\n🎉 TEST PASSED!")
                print("Matches are generated without time scheduling considerations")
            else:
                print("\n❌ TEST FAILED!")
                
        except Exception as e:
            print(f"\n❌ ERROR IN TEST EXECUTION: {e}")
            import traceback
            traceback.print_exc()