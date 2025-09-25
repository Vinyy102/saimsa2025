#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_full_integration():
    """Test the full integration from routes to group stage service"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.services.group_stage_service import GroupStageService
        from app.services.tournament_service import TournamentService
        from app.models import Team, Match, Sport
        from app import db
        
        # Check sports in database
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        
        # Check if we have existing teams
        existing_teams = Team.query.all()
        print(f"Found {len(existing_teams)} existing teams in database")
        
        if len(existing_teams) < 16:
            print("Not enough teams for testing. Please add more teams to the database.")
            return
            
        # Test each sport through the tournament service (which mimics the route calls)
        sport_codes = ["soccer", "netball", "snooker", "snooker_doubles"]
        
        for sport_code in sport_codes:
            print(f"\n{'='*60}")
            print(f"INTEGRATION TEST FOR: {sport_code.upper()}")
            print(f"{'='*60}")
            
            # Find the sport in database
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport '{sport_code}' not found in database")
                continue
                
            print(f"Found sport: {sport.name} (ID: {sport.id})")
            
            # Get teams for this sport
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            if len(sport_teams) < 8:
                print(f"Not enough teams for {sport_code} (found {len(sport_teams)}, need at least 8)")
                continue
                
            team_ids = [team.id for team in sport_teams[:24]]  # Use first 24 teams
            print(f"Using {len(team_ids)} teams for {sport_code}")
            
            try:
                # Clean up any existing matches
                Match.query.delete()
                db.session.commit()
                
                # Test through tournament service (mimics route call)
                print(f"Testing through tournament service...")
                start_date = datetime.now() + timedelta(days=1)
                
                result = TournamentService.generate_tournament_for_sport(
                    sport_id=sport.id,
                    team_ids=team_ids,
                    start_date=start_date
                )
                
                if result['success']:
                    print(f"  Tournament creation successful!")
                    print(f"  Teams count: {result['teams_count']}")
                    print(f"  Fixtures created: {result['fixtures_created']}")
                    
                    # Check the actual matches created
                    matches = Match.query.filter_by(stage='group').all()
                    print(f"  Actual group matches created: {len(matches)}")
                    
                    # Check group distribution
                    group_matches = {}
                    for match in matches:
                        group_name = match.group_name.replace("Group ", "")
                        if group_name not in group_matches:
                            group_matches[group_name] = 0
                        group_matches[group_name] += 1
                    
                    print(f"  Groups created: {len(group_matches)}")
                    print(f"  Groups: {sorted(group_matches.keys())}")
                    
                    if len(group_matches) == 8:
                        print(f"  ✓ SUCCESS: Exactly 8 groups created for {sport_code}!")
                    else:
                        print(f"  ✗ ISSUE: Expected 8 groups for {sport_code}, but got {len(group_matches)} groups")
                        
                    # Show matches per group
                    for group, count in sorted(group_matches.items()):
                        print(f"    Group {group}: {count} matches")
                else:
                    print(f"  Tournament creation failed: {result['error']}")
                    
            except Exception as e:
                print(f"Error testing {sport_code}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # Clean up test data
        print("\nCleaning up test data...")
        Match.query.delete()
        db.session.commit()
        
        print("\nIntegration test completed.")

if __name__ == "__main__":
    test_full_integration()