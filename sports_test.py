#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_sports_group_generation():
    """Test the group stage generation for all specific sports"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.services.group_stage_service import GroupStageService
        from app.models import Team, Match
        from app import db
        
        # Check if we have existing teams
        existing_teams = Team.query.all()
        print(f"Found {len(existing_teams)} existing teams in database")
        
        if len(existing_teams) < 16:
            print("Not enough teams for testing. Please add more teams to the database.")
            return
            
        # Use first 32 teams for testing
        team_ids = [team.id for team in existing_teams[:32]]
        print(f"Using {len(team_ids)} teams for testing")
        
        # Test sports
        sports = ["soccer", "netball", "snooker", "snooker_doubles"]
        
        for sport in sports:
            print(f"\n{'='*60}")
            print(f"Testing group stage generation for {sport.upper()} with 32 teams...")
            print(f"{'='*60}")
            
            try:
                # Clean up any existing group matches
                Match.query.filter_by(stage='group').delete()
                db.session.commit()
                
                start_date = datetime.now() + timedelta(days=1)
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    venue_ids=[],
                    start_date=start_date,
                    sport_code=sport
                )
                
                print(f"Group stage generation result:")
                print(f"  Fixtures created: {result['fixtures_created']}")
                print(f"  Number of groups: {result['num_groups']}")
                print(f"  Group sizes: {result['group_sizes']}")
                print(f"  Groups: {list(result['groups'].keys())}")
                
                # Verify each group has the correct structure
                for group_name, teams in result['groups'].items():
                    print(f"  Group {group_name}: {len(teams)} teams")
                
                # Check the matches created
                matches = Match.query.filter_by(stage='group').all()
                print(f"\nTotal matches created: {len(matches)}")
                
                # Group matches by group
                group_matches = {}
                for match in matches:
                    group_name = match.group_name.replace("Group ", "")
                    if group_name not in group_matches:
                        group_matches[group_name] = 0
                    group_matches[group_name] += 1
                
                print("Matches per group:")
                for group, count in sorted(group_matches.items()):
                    print(f"  Group {group}: {count} matches")
                    
                # Verify we have exactly 8 groups
                if len(group_matches) == 8:
                    print(f"\n✓ SUCCESS: Exactly 8 groups created for {sport} as requested!")
                else:
                    print(f"\n✗ ISSUE: Expected 8 groups for {sport}, but got {len(group_matches)} groups")
                    
                # Check that no group has more than 7 teams
                max_group_size = max(result['group_sizes'])
                if max_group_size <= 7:
                    print(f"✓ SUCCESS: No group has more than 7 teams for {sport}")
                else:
                    print(f"✗ ISSUE: Found group with more than 7 teams for {sport}")
                    
            except Exception as e:
                print(f"Error in group stage generation for {sport}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # Clean up test data
        print("\nCleaning up test data...")
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        print("All sports tests completed.")

if __name__ == "__main__":
    test_sports_group_generation()