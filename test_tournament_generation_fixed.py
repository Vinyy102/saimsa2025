#!/usr/bin/env python3
"""
Test script to check tournament generation functionality with correct admin ID
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(__file__))

def test_tournament_generation():
    """Test tournament generation functionality"""
    print("=== TOURNAMENT GENERATION TEST ===")
    
    try:
        # Import and initialize the app
        from app import create_app
        app = create_app()
        
        with app.app_context():
            # Import required modules
            from app.models import Sport, Team, Match, Tournament, Admin
            from app.services.tournament_service import TournamentService
            from app.services.group_stage_service import GroupStageService
            from app import db
            
            print("1. Database connection and model imports: OK")
            
            # Check if we have any sports with teams
            print("2. Looking for sports with sufficient teams...")
            
            sports_with_teams = []
            all_sports = Sport.query.all()
            
            for sport in all_sports:
                team_count = Team.query.filter_by(sport_id=sport.id).count()
                if team_count >= 6:
                    sports_with_teams.append((sport, team_count))
                    print(f"   Found {sport.name} with {team_count} teams")
            
            if not sports_with_teams:
                print("   No sports found with sufficient teams (minimum 6 required)")
                print("   Trying to find any sport with teams...")
                
                for sport in all_sports[:5]:  # Check first 5 sports
                    team_count = Team.query.filter_by(sport_id=sport.id).count()
                    print(f"   {sport.name}: {team_count} teams")
                
                print("   Test completed - insufficient teams for tournament generation")
                return
            
            # Use the first sport with sufficient teams
            sport, team_count = sports_with_teams[0]
            print(f"3. Using sport '{sport.name}' with {team_count} teams")
            
            # Get team IDs for this sport
            teams = Team.query.filter_by(sport_id=sport.id).limit(8).all()  # Use 8 teams for testing
            team_ids = [team.id for team in teams]
            print(f"   Selected team IDs: {team_ids}")
            
            # Get the first available admin
            admin = Admin.query.first()
            if not admin:
                print("   ERROR: No admin found in database")
                return
            
            print(f"   Using admin ID: {admin.id} (Username: {admin.username})")
            
            # Clear any existing tournaments for this sport
            print("4. Clearing existing tournaments for this sport...")
            existing_tournaments = Tournament.query.filter_by(sport_id=sport.id).all()
            for tournament in existing_tournaments:
                # Remove team associations
                tournament.teams.clear()
                db.session.delete(tournament)
            db.session.commit()
            print(f"   Cleared {len(existing_tournaments)} existing tournaments")
            
            # Clear any existing matches
            print("5. Clearing existing matches...")
            match_count = Match.query.count()
            if match_count > 0:
                Match.query.delete()
                db.session.commit()
                print(f"   Cleared {match_count} existing matches")
            else:
                print("   No existing matches to clear")
            
            # Try to generate a tournament
            print("6. Attempting to generate tournament...")
            try:
                result = TournamentService.generate_tournament_for_sport(
                    sport_id=sport.id,
                    team_ids=team_ids,
                    created_by_id=admin.id  # Use the actual admin ID
                )
                
                if result['success']:
                    print(f"   SUCCESS: Tournament created")
                    print(f"   Tournament ID: {result['tournament'].id}")
                    print(f"   Teams count: {result['teams_count']}")
                    print(f"   Fixtures created: {result['fixtures_created']}")
                    
                    # Check the created matches
                    created_matches = Match.query.filter_by(tournament_id=result['tournament'].id).count()
                    print(f"   Matches in database: {created_matches}")
                    
                    # Show some match details
                    sample_matches = Match.query.filter_by(tournament_id=result['tournament'].id).limit(5).all()
                    print(f"   Sample matches:")
                    for match in sample_matches:
                        print(f"     {match.home_team.name} vs {match.away_team.name} (Group {match.group_name})")
                        
                    print("=== TOURNAMENT GENERATION TEST SUCCESSFUL ===")
                else:
                    print(f"   FAILED: {result['error']}")
                    print("=== TOURNAMENT GENERATION TEST FAILED ===")
                    
            except Exception as e:
                print(f"   ERROR during tournament generation: {e}")
                import traceback
                traceback.print_exc()
                print("=== TOURNAMENT GENERATION TEST FAILED ===")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        print("=== TOURNAMENT GENERATION TEST FAILED ===")

if __name__ == "__main__":
    test_tournament_generation()