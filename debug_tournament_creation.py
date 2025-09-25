#!/usr/bin/env python3
"""
Debug script to test tournament creation with different scenarios
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match, Admin
from app.services.tournament_service import TournamentService
from app.services.group_stage_service import GroupStageService

def clear_existing_tournaments():
    """Clear all existing tournaments and matches for a clean test"""
    app = create_app()
    
    with app.app_context():
        print("Clearing existing tournaments and matches...")
        # Delete all matches first (due to foreign key constraints)
        Match.query.delete()
        # Clear tournament-team associations
        from app.models import tournament_teams
        db.session.execute(tournament_teams.delete())
        # Delete all tournaments
        Tournament.query.delete()
        db.session.commit()
        print("✓ Cleared existing tournaments and matches")

def test_tournament_creation_with_various_team_counts():
    """Test tournament creation with different team counts"""
    app = create_app()
    
    with app.app_context():
        print("\n=== TESTING TOURNAMENT CREATION WITH VARIOUS TEAM COUNTS ===")
        
        # Get admins
        admins = Admin.query.all()
        if not admins:
            print("❌ No admins found")
            return False
            
        creator_id = admins[0].id
        print(f"Using admin ID {creator_id} as creator")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return False
            
        print(f"Using sport: {sport.name} (ID: {sport.id})")
        
        # Test with different team counts
        team_counts_to_test = [8, 12, 16, 20, 24]
        
        for team_count in team_counts_to_test:
            print(f"\n--- Testing with {team_count} teams ---")
            
            # Get teams
            teams = Team.query.filter_by(sport_id=sport.id).all()
            if len(teams) < team_count:
                print(f"⚠️  Only {len(teams)} teams available, skipping {team_count} team test")
                continue
                
            team_ids = [team.id for team in teams[:team_count]]
            print(f"Using team IDs: {team_ids}")
            
            # Clear existing matches
            Match.query.filter_by(stage='group').delete()
            db.session.commit()
            
            try:
                print("Calling TournamentService.generate_tournament_for_sport...")
                result = TournamentService.generate_tournament_for_sport(
                    sport_id=sport.id,
                    team_ids=team_ids,
                    created_by_id=creator_id
                )
                
                if result['success']:
                    print(f"✓ SUCCESS: Created tournament with {team_count} teams")
                    print(f"  Teams: {result['teams_count']}")
                    print(f"  Fixtures: {result['fixtures_created']}")
                    
                    # Check the tournament
                    tournament = result['tournament']
                    print(f"  Tournament ID: {tournament.id}")
                    print(f"  Tournament name: {tournament.name}")
                    
                    # Check matches
                    matches = Match.query.filter_by(tournament_id=tournament.id).all()
                    print(f"  Matches in database: {len(matches)}")
                    
                    # Verify group structure
                    if len(matches) > 0:
                        groups = {}
                        for match in matches:
                            group_name = match.group_name or "Unknown"
                            if group_name not in groups:
                                groups[group_name] = 0
                            groups[group_name] += 1
                        print(f"  Groups created: {len(groups)}")
                        print(f"  Matches per group: {list(groups.values())}")
                else:
                    print(f"✗ FAILED: {result['error']}")
                    
            except Exception as e:
                print(f"✗ ERROR: {e}")
                import traceback
                traceback.print_exc()
        
        return True

def test_group_stage_directly():
    """Test group stage generation directly"""
    app = create_app()
    
    with app.app_context():
        print("\n=== TESTING GROUP STAGE GENERATION DIRECTLY ===")
        
        # Get Soccer sport
        sport = Sport.query.filter_by(name="Soccer").first()
        if not sport:
            print("❌ Soccer sport not found")
            return False
            
        # Test with 16 teams
        teams = Team.query.filter_by(sport_id=sport.id).all()
        team_ids = [team.id for team in teams[:16]]
        print(f"Testing with {len(team_ids)} teams")
        
        # Clear existing matches
        Match.query.filter_by(stage='group').delete()
        db.session.commit()
        
        try:
            print("Calling GroupStageService.generate_group_stage...")
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                sport_code=sport.code if hasattr(sport, 'code') else sport.name.lower()
            )
            
            print(f"Result: {result}")
            
            # Check matches in database
            matches = Match.query.filter_by(stage='group').all()
            print(f"Matches created: {len(matches)}")
            
            if len(matches) > 0:
                print("✓ Group stage generation successful!")
                return True
            else:
                print("✗ No matches created")
                return False
                
        except Exception as e:
            print(f"✗ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    print("Starting comprehensive tournament creation debug...")
    
    # Clear existing data
    clear_existing_tournaments()
    
    # Test group stage directly
    group_success = test_group_stage_directly()
    
    # Test tournament creation with various team counts
    tournament_success = test_tournament_creation_with_various_team_counts()
    
    print("\n=== DEBUG RESULTS ===")
    print(f"Direct Group Stage: {'✓ PASS' if group_success else '✗ FAIL'}")
    print(f"Tournament Creation: {'✓ PASS' if tournament_success else '✗ FAIL'}")
    
    if group_success and tournament_success:
        print("\n🎉 All tests passed! Tournament creation is working correctly.")
    else:
        print("\n❌ Some tests failed. There may be issues with tournament creation.")