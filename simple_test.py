#!/usr/bin/env python3
"""
Simple test to verify group stage generation works correctly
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

    def simple_test():
        """Simple test to verify group stage generation"""
        print("Running simple test...")
        
        # Count existing matches
        initial_matches = Match.query.filter(Match.stage == 'group').count()
        print(f"Initial group matches in database: {initial_matches}")
        
        # Create some test teams (minimum 6 required, we'll create 8)
        # Use UUID to ensure unique names
        unique_id = str(uuid.uuid4())[:8]
        teams = []
        for i in range(8):
            team = Team(
                name=f"Simple Test Team {unique_id}-{i+1}",
                coach=f"Coach {unique_id}-{i+1}",
                sport_id=1  # Assuming soccer
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        # Get team IDs
        team_ids = [team.id for team in teams]
        print(f"Created {len(team_ids)} test teams")
        
        # Generate group stage matches
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],  # No venues provided
                sport_code='soccer'
            )
            
            print(f"Group stage service returned: {result}")
            
            # Count matches after generation
            final_matches = Match.query.filter(Match.stage == 'group').count()
            print(f"Final group matches in database: {final_matches}")
            print(f"New matches created: {final_matches - initial_matches}")
            
            # Check our specific matches
            our_matches = Match.query.filter(
                Match.stage == 'group',
                Match.home_team_id.in_(team_ids)
            ).all()
            
            print(f"Matches for our teams: {len(our_matches)}")
            
            if len(our_matches) > 0:
                # Check the date field of the first match
                first_match = our_matches[0]
                print(f"First match date: {first_match.date}")
                print(f"Is datetime.min: {first_match.date == datetime.min}")
                
                # Clean up
                for match in our_matches:
                    db.session.delete(match)
                    
                for team in teams:
                    db.session.delete(team)
                    
                db.session.commit()
                print("Cleanup completed")
                return True
            else:
                # Clean up teams only
                for team in teams:
                    db.session.delete(team)
                db.session.commit()
                print("Cleanup completed")
                return False
                
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            # Clean up in case of error
            try:
                db.session.rollback()
                # Try to clean up
                our_matches = Match.query.filter(
                    Match.stage == 'group',
                    Match.home_team_id.in_(team_ids)
                ).all()
                
                for match in our_matches:
                    db.session.delete(match)
                    
                for team in teams:
                    db.session.delete(team)
                    
                db.session.commit()
            except:
                pass
            return False

    if __name__ == "__main__":
        print("SIMPLE GROUP STAGE TEST")
        print("=" * 30)
        success = simple_test()
        if success:
            print("\n🎉 TEST PASSED!")
        else:
            print("\n❌ TEST FAILED!")