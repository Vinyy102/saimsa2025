#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_routes_integration():
    """Test the integration between routes and group stage service"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    # Create a test client
    with app.test_client() as client:
        with app.app_context():
            from app.services.group_stage_service import GroupStageService
            from app.models import Team, Match, Sport
            from app import db
            
            # Check if we have existing teams
            existing_teams = Team.query.all()
            print(f"Found {len(existing_teams)} existing teams in database")
            
            if len(existing_teams) < 16:
                print("Not enough teams for testing. Please add more teams to the database.")
                return
                
            # Find soccer sport
            soccer_sport = Sport.query.filter_by(code='soccer').first()
            if not soccer_sport:
                print("Soccer sport not found in database")
                return
                
            # Use first 24 teams for testing
            team_ids = [team.id for team in existing_teams[:24]]
            print(f"Using {len(team_ids)} teams for testing")
            
            print(f"\nTesting direct service call for soccer...")
            try:
                start_date = datetime.now() + timedelta(days=1)
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    venue_ids=[],
                    start_date=start_date,
                    sport_code="soccer"
                )
                
                print(f"Group stage generation result:")
                print(f"  Fixtures created: {result['fixtures_created']}")
                print(f"  Number of groups: {result['num_groups']}")
                print(f"  Group sizes: {result['group_sizes']}")
                
                # Verify we have exactly 8 groups
                if result['num_groups'] == 8:
                    print(f"✓ SUCCESS: Exactly 8 groups created for soccer as requested!")
                else:
                    print(f"✗ ISSUE: Expected 8 groups for soccer, but got {result['num_groups']} groups")
                    
                # Check that no group has more than 7 teams
                max_group_size = max(result['group_sizes'])
                if max_group_size <= 7:
                    print(f"✓ SUCCESS: No group has more than 7 teams for soccer")
                else:
                    print(f"✗ ISSUE: Found group with more than 7 teams for soccer")
                    
            except Exception as e:
                print(f"Error in group stage generation for soccer: {str(e)}")
                import traceback
                traceback.print_exc()
            
            # Clean up test data
            print("\nCleaning up test data...")
            Match.query.filter_by(stage='group').delete()
            db.session.commit()
            
            print("Route integration test completed.")

if __name__ == "__main__":
    test_routes_integration()