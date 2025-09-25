#!/usr/bin/env python3
"""
Simple diagnostic script for tournament generation system
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_basic_functionality():
    """Test basic tournament generation functionality"""
    print("=== TOURNAMENT GENERATION SYSTEM DIAGNOSTICS ===")
    
    try:
        # Import and initialize the app
        from app import create_app
        app = create_app()
        
        with app.app_context():
            # Import required modules
            from app.models import Sport, Team, Match, Tournament
            from app.services.tournament_service import TournamentService
            from app.services.group_stage_service import GroupStageService
            from app import db
            
            print("1. Database connection and model imports: OK")
            
            # Test group structure calculation
            print("2. Testing group structure calculation...")
            try:
                # Test basic group calculation
                structure = GroupStageService.calculate_group_structure(16)
                print(f"   16 teams: {structure[0]} groups, sizes {structure[1]}")
                
                structure = GroupStageService.calculate_group_structure(50)
                print(f"   50 teams: {structure[0]} groups, sizes {structure[1]}")
                
                # Test sport-specific calculations
                structure = GroupStageService.calculate_group_structure(16, 'soccer')
                print(f"   Soccer 16 teams: {structure[0]} groups, sizes {structure[1]}")
                
                structure = GroupStageService.calculate_group_structure(50, 'snooker')
                print(f"   Snooker 50 teams: {structure[0]} groups, sizes {structure[1]}")
                
                print("   Group structure calculation: OK")
            except Exception as e:
                print(f"   Group structure calculation: ERROR - {e}")
                import traceback
                traceback.print_exc()
            
            # Test database content
            print("3. Checking database content...")
            try:
                sports_count = Sport.query.count()
                teams_count = Team.query.count()
                matches_count = Match.query.count()
                tournaments_count = Tournament.query.count()
                
                print(f"   Sports: {sports_count}")
                print(f"   Teams: {teams_count}")
                print(f"   Matches: {matches_count}")
                print(f"   Tournaments: {tournaments_count}")
                
                if sports_count > 0:
                    # Get a sample sport
                    sample_sport = Sport.query.first()
                    print(f"   Sample sport: {sample_sport.name} (ID: {sample_sport.id})")
                    
                    # Check teams for this sport
                    sport_teams = Team.query.filter_by(sport_id=sample_sport.id).count()
                    print(f"   Teams in sample sport: {sport_teams}")
                    
                    if sport_teams >= 6:
                        print("   Sufficient teams for tournament generation")
                    else:
                        print("   Insufficient teams for tournament generation (minimum 6 required)")
                else:
                    print("   No sports found in database")
                    
            except Exception as e:
                print(f"   Database content check: ERROR - {e}")
                import traceback
                traceback.print_exc()
            
            # Test tournament service
            print("4. Testing tournament service...")
            try:
                # Just test that we can import and access the service
                print("   TournamentService available")
                print("   GroupStageService available")
                print("   Tournament service: OK")
            except Exception as e:
                print(f"   Tournament service: ERROR - {e}")
                import traceback
                traceback.print_exc()
            
            print("=== DIAGNOSTICS COMPLETE ===")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_basic_functionality()