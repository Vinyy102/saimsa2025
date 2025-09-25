#!/usr/bin/env python3
"""
Script to verify team counts for each sport in the database
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app
from app.models import Sport, Team

def verify_team_counts():
    app = create_app()
    
    with app.app_context():
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        print("\nTeam counts by sport:")
        print("-" * 40)
        
        total_teams = 0
        for sport in sports:
            team_count = Team.query.filter_by(sport_id=sport.id).count()
            total_teams += team_count
            print(f"{sport.name:25} : {team_count:3} teams")
        
        print("-" * 40)
        print(f"Total teams in database: {total_teams}")

if __name__ == "__main__":
    verify_team_counts()