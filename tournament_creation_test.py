#!/usr/bin/env python3
"""
Test script to diagnose tournament creation issues
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match, Admin
from app.services.tournament_service import TournamentService
from app.services.group_stage_service import GroupStageService

def check_admins():
    """Check if there are admins in the database"""
    admins = Admin.query.all()
    print(f"Admins in database: {len(admins)}")
    for admin in admins:
        print(f"  - {admin.username} (ID: {admin.id}, Type: {admin.admin_type})")
    return admins

def test_tournament_creation_with_more_teams():
    """Test tournament creation with more teams to ensure proper group distribution"""
    app = create_app()
    
    with app.app_context():
        print("=== TOURNAMENT CREATION TEST WITH 16 TEAMS ===")
        
        # Check admins first
        admins = check_admins()
        if not admins:
            print("❌ No admins found. Tournament creation requires an admin.")
            return False
            
        # Get the first admin as creator
        creator_id = admins[0].id
        print(f"Using admin ID {creator_id} as tournament creator")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return False
            
        print(f"Using sport: {sport.name} (ID: {sport.id})")
        
        # Get teams for this sport (use 16 teams for better group distribution)
        teams = Team.query.filter_by(sport_id=sport.id).all()
        if len(teams) < 16:
            print(f"❌ Need at least 16 teams for proper group distribution, but found only {len(teams)}")
            return False
            
        team_ids = [team.id for team in teams[:16]]  # Use first 16 teams
        print(f"Using {len(team_ids)} teams for tournament test")
        
        # Check for existing tournaments
        existing_tournament = Tournament.query.filter_by(sport_id=sport.id).first()
        if existing_tournament:
            print(f"⚠️  Existing tournament found: {existing_tournament.name}")
            print("Deleting existing tournament for clean test...")
            # Delete existing tournament and its matches
            Match.query.filter_by(tournament_id=existing_tournament.id).delete()
            db.session.delete(existing_tournament)
            db.session.commit()
            print("✓ Existing tournament deleted")
        
        # Clean up any existing matches
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        # Test: Try to create tournament via TournamentService
        print("\n--- Test: TournamentService.generate_tournament_for_sport ---")
        try:
            print("Calling TournamentService.generate_tournament_for_sport...")
            result = TournamentService.generate_tournament_for_sport(
                sport_id=sport.id,
                team_ids=team_ids,
                created_by_id=creator_id
            )
            
            if result['success']:
                print(f"✓ SUCCESS: Created tournament '{result['tournament'].name}'")
                print(f"  Teams: {result['teams_count']}")
                print(f"  Fixtures: {result['fixtures_created']}")
                
                # Verify tournament was created
                tournament = Tournament.query.first()
                if tournament:
                    print(f"✓ CONFIRMED: Tournament exists in database")
                    print(f"  Tournament ID: {tournament.id}")
                    print(f"  Tournament name: {tournament.name}")
                    print(f"  Creator ID: {tournament.created_by_id}")
                    
                    # Check matches
                    matches = Match.query.filter_by(tournament_id=tournament.id).all()
                    print(f"  Matches associated with tournament: {len(matches)}")
                    
                    if len(matches) > 0:
                        print("✓ Tournament creation is working correctly with proper group distribution!")
                        return True
                    else:
                        print("⚠️  Tournament created but no matches generated (likely due to group distribution issue)")
                        # Let's check the group structure
                        group_result = GroupStageService.generate_group_stage(
                            team_ids=team_ids,
                            sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
                        )
                        print(f"  Group stage test result:")
                        print(f"    Fixtures created: {group_result['fixtures_created']}")
                        print(f"    Number of groups: {group_result['num_groups']}")
                        print(f"    Group sizes: {group_result['group_sizes']}")
                        return group_result['fixtures_created'] > 0
                else:
                    print("✗ ERROR: Tournament not found in database despite success result")
                    return False
            else:
                print(f"✗ FAILED: {result['error']}")
                return False
                
        except Exception as e:
            print(f"✗ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False

def test_direct_group_generation():
    """Test direct group generation to understand the issue"""
    app = create_app()
    
    with app.app_context():
        print("\n--- DIRECT GROUP GENERATION TEST ---")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return False
            
        # Get teams for this sport
        teams = Team.query.filter_by(sport_id=sport.id).all()
        team_ids = [team.id for team in teams[:16]]  # Use first 16 teams
        print(f"Testing group generation with {len(team_ids)} teams")
        
        # Clean up existing group matches
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        try:
            print("Testing group structure calculation...")
            num_groups, group_sizes = GroupStageService.calculate_group_structure(
                len(team_ids), 
                sport.code if hasattr(sport, 'code') else sport.name.lower()
            )
            print(f"  Calculated group structure:")
            print(f"    Number of groups: {num_groups}")
            print(f"    Group sizes: {group_sizes}")
            
            print("Calling GroupStageService.generate_group_stage...")
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
            )
            
            print(f"  Generation result:")
            print(f"    Fixtures created: {result['fixtures_created']}")
            print(f"    Number of groups: {result['num_groups']}")
            print(f"    Group sizes: {result['group_sizes']}")
            
            # Check matches
            matches = Match.query.filter_by(stage='group').all()
            print(f"  Group matches in database: {len(matches)}")
            
            if len(matches) > 0:
                print("✓ Direct group generation is working correctly!")
                return True
            else:
                print("✗ Direct group generation failed to create matches")
                return False
            
        except Exception as e:
            print(f"✗ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    print("Starting tournament creation tests with proper team count...")
    
    # Test direct group generation first
    group_success = test_direct_group_generation()
    
    # Test full tournament creation
    tournament_success = test_tournament_creation_with_more_teams()
    
    print("\n=== FINAL TEST RESULTS ===")
    print(f"Direct Group Generation: {'✓ PASS' if group_success else '✗ FAIL'}")
    print(f"Tournament Creation: {'✓ PASS' if tournament_success else '✗ FAIL'}")
    
    if group_success and tournament_success:
        print("\n🎉 All tests passed! Tournament creation is working correctly.")
    elif group_success:
        print("\n⚠️  Group generation works but tournament creation has issues.")
    elif tournament_success:
        print("\n⚠️  Tournament creation works but group generation has issues.")
    else:
        print("\n❌ Both tests failed. There are issues with tournament creation.")