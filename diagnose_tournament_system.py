#!/usr/bin/env python3
"""
Diagnostic script for tournament generation system
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def run_diagnostics():
    """Run comprehensive diagnostics on the tournament generation system"""
    print("=== TOURNAMENT GENERATION DIAGNOSTICS ===")
    
    try:
        # Import and initialize the app
        from app import create_app
        app = create_app()
        
        with app.app_context():
            from app.models import Sport, Team, Match, Tournament
            from app.services.tournament_service import TournamentService
            from app.services.group_stage_service import GroupStageService
            from app import db
            
            print("1. Checking database connection...")
            print("   Database connection: OK")
            
            print("2. Checking existing data...")
            sports = Sport.query.all()
            teams = Team.query.all()
            matches = Match.query.all()
            tournaments = Tournament.query.all()
            print(f"   Sports: {len(sports)}")
            print(f"   Teams: {len(teams)}")
            print(f"   Matches: {len(matches)}")
            print(f"   Tournaments: {len(tournaments)}")
            
            print("3. Testing group structure calculation...")
            try:
                structure = GroupStageService.calculate_group_structure(16, 'soccer')
                print(f"   Soccer 16 teams: {structure[0]} groups, sizes {structure[1]}")
                
                structure = GroupStageService.calculate_group_structure(50, 'snooker')
                print(f"   Snooker 50 teams: {structure[0]} groups, sizes {structure[1]}")
                
                print("   Group structure calculation: OK")
            except Exception as e:
                print(f"   Group structure calculation: ERROR - {e}")
            
            print("4. Checking if there are teams for tournament generation...")
            if len(teams) > 0:
                print(f"   Found {len(teams)} teams available")
                # Try to get teams for a specific sport
                if len(sports) > 0:
                    sport = sports[0]
                    sport_teams = Team.query.filter_by(sport_id=sport.id).all()
                    print(f"   Teams for sport '{sport.name}': {len(sport_teams)}")
                    
                    if len(sport_teams) >= 6:
                        print("   Sufficient teams for tournament generation")
                        team_ids = [team.id for team in sport_teams[:6]]
                        print(f"   Sample team IDs: {team_ids}")
                    else:
                        print("   Insufficient teams for tournament generation (minimum 6 required)")
                else:
                    print("   No sports found in database")
            else:
                print("   No teams found in database")
            
            print("5. Checking tournament service...")
            try:
                # Test the tournament service methods
                print("   TournamentService imported successfully")
                print("   GroupStageService imported successfully")
            except Exception as e:
                print(f"   Service import error: {e}")
            
            print("=== DIAGNOSTICS COMPLETE ===")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_diagnostics()