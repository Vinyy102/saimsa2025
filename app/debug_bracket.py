#!/usr/bin/env python3
"""
Debug script to check bracket advancement logic
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up Flask app context
from app import create_app, db
from app.models import Match, Tournament
from app.knockout_service import KnockoutService

def debug_bracket():
    app = create_app()
    
    with app.app_context():
        print("=== Debugging Bracket Advancement ===")
        
        # Get the tournament
        tournament = Tournament.query.first()
        if not tournament:
            print("No tournament found")
            return
            
        print(f"Tournament: {tournament.name}")
        
        # Get all main bracket matches for this tournament
        matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament.id).order_by(Match.round_number, Match.bracket_position).all()
        
        print(f"Found {len(matches)} main bracket matches:")
        for match in matches:
            home_team_name = match.home_team.name if match.home_team else "None"
            away_team_name = match.away_team.name if match.away_team else "None"
            print(f"  Round {match.round_number}, Position {match.bracket_position}: Match {match.id}")
            print(f"    {home_team_name} vs {away_team_name} - Status: {match.status}")
            if match.home_score is not None and match.away_score is not None:
                print(f"    Score: {match.home_score} - {match.away_score}")
                
            # Check what the next match position should be
            if match.status == 'completed' and not match.is_third_place:
                next_round = match.round_number + 1
                next_position = match.bracket_position // 2
                print(f"    Winner should go to Round {next_round}, Position {next_position}")
                
                # Look for that match
                next_match = Match.query.filter_by(
                    stage='main_bracket',
                    round_number=next_round,
                    bracket_position=next_position,
                    tournament_id=tournament.id
                ).first()
                
                if next_match:
                    next_home = next_match.home_team.name if next_match.home_team else "None"
                    next_away = next_match.away_team.name if next_match.away_team else "None"
                    print(f"    Next match found: {next_match.id} - {next_home} vs {next_away}")
                else:
                    print(f"    No next match found at Round {next_round}, Position {next_position}")
            print()
        
        # Try to advance winners
        print("=== Attempting to Advance Winners ===")
        try:
            result = KnockoutService.advance_main_bracket_winners(tournament.id)
            print(f"Advanced {result} winners")
        except Exception as e:
            print(f"Error advancing winners: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    debug_bracket()