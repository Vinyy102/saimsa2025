#!/usr/bin/env python3

import sys
import os
from datetime import datetime, timedelta

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def diagnose_sport_code_issue():
    """Diagnose how sport_code is being determined and passed"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.services.group_stage_service import GroupStageService
        from app.models import Team, Match, Sport
        from app import db
        
        # Check sports in database
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database:")
        for sport in sports:
            print(f"  - {sport.code}: {sport.name}")
        
        # Check if we have existing teams
        existing_teams = Team.query.all()
        print(f"\nFound {len(existing_teams)} existing teams in database")
        
        if len(existing_teams) < 16:
            print("Not enough teams for testing. Please add more teams to the database.")
            return
            
        # Use first 24 teams for testing
        team_ids = [team.id for team in existing_teams[:24]]
        print(f"Using {len(team_ids)} teams for testing")
        
        # Test each sport to see how the sport_code is being determined
        sport_codes = ["soccer", "netball", "snooker", "snooker_doubles"]
        
        for sport_code in sport_codes:
            print(f"\n{'='*60}")
            print(f"TESTING SPORT CODE: {sport_code.upper()}")
            print(f"{'='*60}")
            
            # Find the sport in database
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport '{sport_code}' not found in database")
                continue
                
            print(f"Found sport in database: {sport.name} (ID: {sport.id})")
            
            # Test how sport_code is determined in tournament service
            print(f"Testing sport_code determination...")
            sport_code_determined = sport.code if hasattr(sport, 'code') else sport.name.lower()
            print(f"  Determined sport_code: '{sport_code_determined}'")
            
            if sport_code_determined != sport_code:
                print(f"  ⚠️  WARNING: Determined sport_code '{sport_code_determined}' != expected '{sport_code}'")
            
            # Test the group generation with the determined sport_code
            try:
                # Clean up any existing group matches
                Match.query.filter_by(stage='group').delete()
                db.session.commit()
                
                print(f"Testing group generation with sport_code: '{sport_code_determined}'")
                start_date = datetime.now() + timedelta(days=1)
                result = GroupStageService.generate_group_stage(
                    team_ids=team_ids,
                    venue_ids=[],
                    start_date=start_date,
                    sport_code=sport_code_determined
                )
                
                print(f"  Fixtures created: {result['fixtures_created']}")
                print(f"  Number of groups: {result['num_groups']}")
                print(f"  Group sizes: {result['group_sizes']}")
                
                # Verify the result
                if result['num_groups'] == 8:
                    print(f"  ✓ SUCCESS: Exactly 8 groups created for {sport_code}")
                else:
                    print(f"  ✗ ISSUE: Expected 8 groups for {sport_code}, but got {result['num_groups']} groups")
                    
            except Exception as e:
                print(f"Error testing {sport_code}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # Clean up test data
        print("\nCleaning up test data...")
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        print("\nSport code diagnosis completed.")

if __name__ == "__main__":
    diagnose_sport_code_issue()