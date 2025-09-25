#!/usr/bin/env python3
"""
Complete test script to verify that tournaments can be generated without date/time features
This script will create teams if needed and then test tournament generation
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match
from app.services.group_stage_service import GroupStageService

def create_test_teams(sport, count=8):
    """Create test teams for a sport"""
    print(f"Creating {count} test teams for {sport.name}...")
    
    teams = []
    for i in range(count):
        team_name = f"{sport.name} Team {i+1}"
        # Check if team already exists
        existing_team = Team.query.filter_by(name=team_name, sport_id=sport.id).first()
        if existing_team:
            teams.append(existing_team)
        else:
            team = Team(
                name=team_name,
                sport_id=sport.id
            )
            db.session.add(team)
            teams.append(team)
    
    db.session.commit()
    print(f"✓ Created/verified {len(teams)} teams")
    return [team.id for team in teams]

def test_tournament_generation():
    """Test tournament generation without date/time features"""
    app = create_app()
    
    with app.app_context():
        # Check if we have existing sports
        sports = Sport.query.all()
        if not sports:
            print("No sports found in database.")
            return False
            
        # Get the first sport
        sport = sports[0]
        print(f"Using sport: {sport.name} (ID: {sport.id})")
        
        # Check if we have enough teams for this sport
        teams = Team.query.filter_by(sport_id=sport.id).all()
        if len(teams) < 8:
            print(f"Found only {len(teams)} teams for {sport.name}, creating more...")
            team_ids = create_test_teams(sport, 8)
        else:
            team_ids = [team.id for team in teams[:8]]
            print(f"Using existing {len(team_ids)} teams")
        
        # Clean up any existing group matches
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        # Test group stage generation without start_date parameter
        print("\n--- Testing GroupStageService.generate_group_stage ---")
        try:
            # This should work without requiring start_date
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
            )
            
            print(f"✓ Successfully generated group stage")
            print(f"  Fixtures created: {result['fixtures_created']}")
            print(f"  Number of groups: {result['num_groups']}")
            
            # Check matches
            matches = Match.query.filter_by(stage='group').all()
            print(f"  Total group matches in database: {len(matches)}")
            
            # Verify matches were created
            if matches:
                first_match = matches[0]
                print(f"  First match date: {first_match.date}")
                print(f"  First match stage: {first_match.stage}")
                print(f"  First match tournament_id: {first_match.tournament_id}")
                
                print("\n✓ SUCCESS: Group stage can be generated without requiring date/time features")
                return True
            else:
                print("✗ ISSUE: No matches were created")
                return False
                
        except Exception as e:
            print(f"✗ Error generating group stage: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = test_tournament_generation()
    if success:
        print("\n🎉 Overall test result: SUCCESS")
    else:
        print("\n❌ Overall test result: FAILED")