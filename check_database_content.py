#!/usr/bin/env python3
"""
Check database content to see what sports and teams are available
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team, Tournament, Match

def check_database_content():
    """Check what's in the database"""
    app = create_app()
    
    with app.app_context():
        # Check sports
        sports = Sport.query.all()
        print(f"Sports in database: {len(sports)}")
        for sport in sports:
            print(f"  - {sport.name} (ID: {sport.id}, Code: {sport.code})")
            
            # Check teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"    Teams: {len(teams)}")
            for team in teams[:5]:  # Show first 5 teams
                print(f"      - {team.name}")
            if len(teams) > 5:
                print(f"      ... and {len(teams) - 5} more")
                
        # Check tournaments
        tournaments = Tournament.query.all()
        print(f"\nTournaments in database: {len(tournaments)}")
        for tournament in tournaments:
            print(f"  - {tournament.name} (Sport: {tournament.sport.name if tournament.sport else 'Unknown'})")
            
        # Check matches
        matches = Match.query.all()
        print(f"\nMatches in database: {len(matches)}")
        group_matches = Match.query.filter_by(stage='group').all()
        print(f"  Group stage matches: {len(group_matches)}")
        knockout_matches = Match.query.filter_by(stage='knockout').all()
        print(f"  Knockout matches: {len(knockout_matches)}")

if __name__ == "__main__":
    check_database_content()