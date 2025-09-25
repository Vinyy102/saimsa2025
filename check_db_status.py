#!/usr/bin/env python3
"""
Check the current status of the database
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Tournament, Match, Team, Sport, Admin

def check_database_status():
    """Check the current status of the database"""
    app = create_app()
    
    with app.app_context():
        print("=== DATABASE STATUS ===")
        print(f"Tournaments: {Tournament.query.count()}")
        print(f"Matches: {Match.query.count()}")
        print(f"Teams: {Team.query.count()}")
        print(f"Sports: {Sport.query.count()}")
        print(f"Admins: {Admin.query.count()}")
        
        # Check first tournament
        first_tournament = Tournament.query.first()
        if first_tournament:
            print(f"\nFirst tournament: {first_tournament.name}")
            print(f"  ID: {first_tournament.id}")
            print(f"  Sport ID: {first_tournament.sport_id}")
            print(f"  Creator ID: {first_tournament.created_by_id}")
            print(f"  Status: {first_tournament.status}")
            print(f"  Start date: {first_tournament.start_date}")
            print(f"  End date: {first_tournament.end_date}")
            
            # Check matches for this tournament
            tournament_matches = Match.query.filter_by(tournament_id=first_tournament.id).count()
            print(f"  Matches in tournament: {tournament_matches}")
        
        # Check admins
        admins = Admin.query.all()
        print(f"\nAdmins:")
        for admin in admins:
            print(f"  - {admin.username} (ID: {admin.id}, Type: {admin.admin_type})")
        
        # Check sports
        sports = Sport.query.all()
        print(f"\nSports:")
        for sport in sports:
            print(f"  - {sport.name} (ID: {sport.id}, Code: {sport.code})")
            sport_teams = Team.query.filter_by(sport_id=sport.id).count()
            print(f"    Teams: {sport_teams}")

if __name__ == "__main__":
    check_database_status()