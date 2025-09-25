#!/usr/bin/env python3
"""
Debug script to check matches in the database and understand the knockout bracket advancement issue
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up Flask app context
from app import create_app, db
from app.models import Match, Tournament

def debug_matches():
    app = create_app()
    
    with app.app_context():
        print("=== Debugging Matches ===")
        
        # Get all tournaments
        tournaments = Tournament.query.all()
        print(f"Found {len(tournaments)} tournaments:")
        for t in tournaments:
            print(f"  - {t.id}: {t.name} (finished: {t.is_finished}, deleted: {t.is_deleted})")
            
            # Get matches for this tournament
            matches = Match.query.filter_by(tournament_id=t.id).all()
            print(f"    Matches: {len(matches)}")
            
            # Group matches by stage and round
            stages = {}
            for match in matches:
                stage_key = f"{match.stage}_round_{match.round_number}"
                if stage_key not in stages:
                    stages[stage_key] = []
                stages[stage_key].append(match)
            
            for stage_key, stage_matches in stages.items():
                print(f"      {stage_key}: {len(stage_matches)} matches")
                for match in stage_matches:
                    home_team_name = match.home_team.name if match.home_team else "None"
                    away_team_name = match.away_team.name if match.away_team else "None"
                    print(f"        Match {match.id}: {home_team_name} vs {away_team_name} - Status: {match.status}")
        
        print("\n=== Checking for Main Bracket Matches ===")
        # Check specifically for main bracket matches
        main_bracket_matches = Match.query.filter_by(stage='main_bracket').all()
        print(f"Found {len(main_bracket_matches)} main bracket matches:")
        for match in main_bracket_matches:
            tournament_name = match.tournament.name if match.tournament else "None"
            home_team_name = match.home_team.name if match.home_team else "None"
            away_team_name = match.away_team.name if match.away_team else "None"
            print(f"  Tournament: {tournament_name}")
            print(f"  Match {match.id}: Round {match.round_number}, Position {match.bracket_position}")
            print(f"    {home_team_name} vs {away_team_name} - Status: {match.status}")
            if match.home_score is not None and match.away_score is not None:
                print(f"    Score: {match.home_score} - {match.away_score}")
            print()

if __name__ == "__main__":
    debug_matches()