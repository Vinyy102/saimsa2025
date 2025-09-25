#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def diagnose_sports_issue():
    """Diagnose why netball, snooker, and snooker doubles aren't working properly"""
    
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
            
        # Use first 24 teams for testing
        team_ids = [team.id for team in existing_teams[:24]]
        print(f"Using {len(team_ids)} teams for testing")
        
        # Test each sport individually to see what's happening
        sports = ["soccer", "netball", "snooker", "snooker_doubles"]
        
        for sport in sports:
            print(f"\n{'='*60}")
            print(f"DIAGNOSING {sport.upper()}")
            print(f"{'='*60}")
            
            try:
                # Clean up any existing group matches
                Match.query.filter_by(stage='group').delete()
                db.session.commit()
                
                # Test the calculate_group_structure method directly
                print(f"Testing calculate_group_structure method...")
                num_groups, group_sizes = GroupStageService.calculate_group_structure(len(team_ids), sport)
                print(f"  Result: {num_groups} groups, sizes: {group_sizes}")
                
                # Check which branch of the code is being executed
                if sport.lower() == 'soccer':
                    print(f"  Soccer branch should be executed")
                    try:
                        num_groups_soccer, group_sizes_soccer = GroupStageService._calculate_groups_for_soccer(len(team_ids))
                        print(f"  _calculate_groups_for_soccer result: {num_groups_soccer} groups, sizes: {group_sizes_soccer}")
                    except Exception as e:
                        print(f"  Error in _calculate_groups_for_soccer: {e}")
                else:
                    specific_sports = ['netball', 'snooker', 'snooker_doubles']
                    if sport.lower() in specific_sports:
                        print(f"  Specific sports branch should be executed")
                        try:
                            num_groups_specific, group_sizes_specific = GroupStageService._calculate_groups_for_specific_sports(len(team_ids))
                            print(f"  _calculate_groups_for_specific_sports result: {num_groups_specific} groups, sizes: {group_sizes_specific}")
                        except Exception as e:
                            print(f"  Error in _calculate_groups_for_specific_sports: {e}")
                
                # Test full group generation
                print(f"\nTesting full group stage generation...")
                start_date = datetime.now() + timedelta(days=1)
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    venue_ids=[],
                    start_date=start_date,
                    sport_code=sport
                )
                
                print(f"  Fixtures created: {result['fixtures_created']}")
                print(f"  Number of groups: {result['num_groups']}")
                print(f"  Group sizes: {result['group_sizes']}")
                
                # Verify the result
                if result['num_groups'] == 8:
                    print(f"  ✓ SUCCESS: Exactly 8 groups created for {sport}")
                else:
                    print(f"  ✗ ISSUE: Expected 8 groups for {sport}, but got {result['num_groups']} groups")
                    
            except Exception as e:
                print(f"Error testing {sport}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # Clean up test data
        print("\nCleaning up test data...")
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        print("\nDiagnosis completed.")

if __name__ == "__main__":
    diagnose_sports_issue()