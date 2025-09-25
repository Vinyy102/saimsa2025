#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_detailed_group_generation():
    """Test the detailed group stage generation to understand the match distribution"""
    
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
        
        if len(existing_teams) < 8:
            print("Not enough teams for testing. Please add more teams to the database.")
            return
            
        # Use first 24 teams for testing to get a better distribution
        team_ids = [team.id for team in existing_teams[:24]]
        print(f"Using {len(team_ids)} teams for testing")
        
        # Test group stage generation for soccer
        print("\nTesting group stage generation for soccer with 24 teams...")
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
            print(f"  Groups: {list(result['groups'].keys())}")
            
            # Verify each group has the correct structure
            for group_name, teams in result['groups'].items():
                print(f"  Group {group_name}: {len(teams)} teams")
                for team in teams:
                    print(f"    - {team.name}")
            
            # Check the matches created
            matches = Match.query.filter_by(stage='group').all()
            print(f"\nTotal matches created: {len(matches)}")
            
            # Group matches by group
            group_matches = {}
            for match in matches:
                group_name = match.group_name.replace("Group ", "")
                if group_name not in group_matches:
                    group_matches[group_name] = []
                group_matches[group_name].append(match)
            
            print("Matches per group:")
            total_matches = 0
            for group, matches_list in sorted(group_matches.items()):
                print(f"  Group {group}: {len(matches_list)} matches")
                total_matches += len(matches_list)
                
                # Show some sample matches
                for i, match in enumerate(matches_list[:3]):  # Show first 3 matches
                    home_team = match.home_team.name if match.home_team else "TBD"
                    away_team = match.away_team.name if match.away_team else "TBD"
                    print(f"    - {home_team} vs {away_team}")
                if len(matches_list) > 3:
                    print(f"    ... and {len(matches_list) - 3} more matches")
            
            print(f"\nTotal matches accounted for: {total_matches}")
                
            # Verify we have exactly 8 groups
            if len(group_matches) == 8:
                print("\n✓ SUCCESS: Exactly 8 groups created as requested!")
            else:
                print(f"\n✗ ISSUE: Expected 8 groups, but got {len(group_matches)} groups")
                
            # Check group sizes
            expected_group_size = len(team_ids) // 8
            remainder = len(team_ids) % 8
            print(f"\nExpected group distribution:")
            print(f"  Teams per group: {expected_group_size} teams per group")
            print(f"  Remainder teams: {remainder} teams to distribute")
            print(f"  Expected distribution: {8-remainder} groups with {expected_group_size} teams, {remainder} groups with {expected_group_size + 1} teams")
                
        except Exception as e:
            print(f"Error in group stage generation: {str(e)}")
            import traceback
            traceback.print_exc()
        
        # Clean up test data
        print("\nCleaning up test data...")
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        print("Test completed.")

if __name__ == "__main__":
    test_detailed_group_generation()