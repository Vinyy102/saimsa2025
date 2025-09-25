#!/usr/bin/env python3
"""
Detailed debug test to see what's happening in group stage generation
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match, Venue
from app.services.group_stage_service import GroupStageService

def create_test_teams(sport, count=16):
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
    return teams

def debug_group_stage_generation():
    """Debug group stage generation step by step"""
    app = create_app()
    
    with app.app_context():
        # Get the first sport
        sport = Sport.query.first()
        if not sport:
            print("No sports found in database.")
            return False
            
        print(f"Using sport: {sport.name} (ID: {sport.id})")
        
        # Create test teams (16 teams to ensure proper group distribution)
        teams = create_test_teams(sport, 16)
        team_ids = [team.id for team in teams]
        print(f"Team IDs: {team_ids}")
        
        # Clean up any existing group matches
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        # Check venues for this sport
        venues = Venue.query.filter_by(sport_id=sport.id, is_active=True).all()
        print(f"Active venues for {sport.name}: {len(venues)}")
        for venue in venues:
            print(f"  - {venue.name} (ID: {venue.id})")
        
        # Test group stage generation with debug info
        print("\n--- Testing GroupStageService.generate_group_stage ---")
        try:
            print("Calling GroupStageService.generate_group_stage...")
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[venue.id for venue in venues] if venues else [],
                sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
            )
            
            print(f"Generation result:")
            print(f"  Fixtures created: {result['fixtures_created']}")
            print(f"  Number of groups: {result['num_groups']}")
            print(f"  Group sizes: {result['group_sizes']}")
            
            # Show group assignments
            print(f"  Group assignments:")
            for team_id, group_name in list(result['group_assignments'].items())[:10]:  # Show first 10
                team = Team.query.get(team_id)
                if team:
                    print(f"    {team.name}: Group {group_name}")
            if len(result['group_assignments']) > 10:
                print(f"    ... and {len(result['group_assignments']) - 10} more")
            
            # Check what was actually added to the database
            matches = Match.query.filter_by(stage='group').all()
            print(f"\nMatches in database after generation: {len(matches)}")
            
            for match in matches[:5]:  # Show first 5 matches
                print(f"  Match ID {match.id}: {match.group_name} - "
                      f"Team {match.home_team_id} vs Team {match.away_team_id} "
                      f"(Status: {match.status}, Date: {match.date})")
            if len(matches) > 5:
                print(f"  ... and {len(matches) - 5} more matches")
            
            if len(matches) > 0:
                print("\n✓ SUCCESS: Group stage generation is working")
                return True
            else:
                print("\n✗ ISSUE: No matches were created")
                return False
                
        except Exception as e:
            print(f"✗ Error generating group stage: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = debug_group_stage_generation()
    if success:
        print("\n🎉 Overall test result: SUCCESS")
    else:
        print("\n❌ Overall test result: FAILED")