#!/usr/bin/env python3
"""
Simple test script to verify that tournaments can be generated without date/time features
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match
from app.services.group_stage_service import GroupStageService

def test_group_stage_generation():
    """Test group stage generation without date/time features"""
    app = create_app()
    
    with app.app_context():
        # Check if we have existing sports and teams
        sports = Sport.query.all()
        if not sports:
            print("No sports found in database. Please add sports first.")
            return
            
        # Get the first sport
        sport = sports[0]
        print(f"Using sport: {sport.name}")
        
        # Get teams for this sport
        teams = Team.query.filter_by(sport_id=sport.id).all()
        if len(teams) < 8:
            print(f"Not enough teams for {sport.name}. Found {len(teams)} teams, need at least 8.")
            return
            
        # Use first 8 teams for testing
        team_ids = [team.id for team in teams[:8]]
        print(f"Using {len(team_ids)} teams: {[team.name for team in teams[:8]]}")
        
        # Clean up any existing matches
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
                
                print("\n✓ SUCCESS: Group stage can be generated without date/time features")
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
    test_group_stage_generation()