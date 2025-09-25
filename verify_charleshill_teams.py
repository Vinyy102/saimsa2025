#!/usr/bin/env python3
"""
Script to verify CHARLESHILL/HUKUNTSI DISTRICT COUNCILS teams were added correctly
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Sport, Team

def verify_charleshill_teams():
    app = create_app()
    
    with app.app_context():
        print("Verifying CHARLESHILL/HUKUNTSI DISTRICT COUNCILS teams...")
        print("=" * 60)
        
        # Find the required sports
        road_running_sport = Sport.query.filter_by(name="10KM ROAD RUNNING").first()
        aerobathon_sport = Sport.query.filter_by(name="AEROBATHON").first()
        
        municipality = "CHARLESHILL/HUKUNTSI DISTRICT COUNCILS"
        
        # Teams that should exist
        expected_teams = [
            f"{municipality} - 10KM ROAD RUNNING",
            f"{municipality} - AEROBATHON"
        ]
        
        print("Checking for expected teams:")
        for team_name in expected_teams:
            team = Team.query.filter_by(name=team_name).first()
            if team:
                print(f"✓ Found team: {team.name}")
                print(f"  - Municipality: {team.municipality}")
                print(f"  - Country: {team.country}")
                print(f"  - Sport ID: {team.sport_id}")
            else:
                print(f"✗ Missing team: {team_name}")
        
        # Show all teams from this municipality
        print("\nAll teams from CHARLESHILL/HUKUNTSI DISTRICT COUNCILS:")
        print("=" * 50)
        municipality_teams = Team.query.filter_by(municipality=municipality).all()
        if municipality_teams:
            for team in municipality_teams:
                sport = Sport.query.get(team.sport_id)
                sport_name = sport.name if sport else "Unknown"
                print(f"- {team.name} (Sport: {sport_name})")
        else:
            print("No teams found from this municipality.")

if __name__ == "__main__":
    verify_charleshill_teams()