#!/usr/bin/env python3
"""
Script to add CHARLESHILL/HUKUNTSI DISTRICT COUNCILS teams for running events in BOTSWANA
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, Sport, Team

def add_charleshill_teams():
    app = create_app()
    
    with app.app_context():
        print("Adding CHARLESHILL/HUKUNTSI DISTRICT COUNCILS teams...")
        print("=" * 60)
        
        # Find the required sports
        road_running_sport = Sport.query.filter_by(name="10KM ROAD RUNNING").first()
        aerobathon_sport = Sport.query.filter_by(name="AEROBATHON").first()
        
        if not road_running_sport:
            print("✗ '10KM ROAD RUNNING' sport not found in database")
            return False
            
        if not aerobathon_sport:
            print("✗ 'AEROBATHON' sport not found in database")
            return False
        
        print(f"✓ Found '10KM ROAD RUNNING' sport (ID: {road_running_sport.id})")
        print(f"✓ Found 'AEROBATHON' sport (ID: {aerobathon_sport.id})")
        
        # Data to add
        municipality = "CHARLESHILL/HUKUNTSI DISTRICT COUNCILS"
        country = "BOTSWANA"
        
        # Teams to create (using the format: Municipality - Sport)
        teams_to_create = [
            {
                "name": f"{municipality} - 10KM ROAD RUNNING",
                "sport_id": road_running_sport.id,
                "municipality": municipality,
                "country": country
            },
            {
                "name": f"{municipality} - AEROBATHON",
                "sport_id": aerobathon_sport.id,
                "municipality": municipality,
                "country": country
            }
        ]
        
        teams_added = 0
        
        for team_data in teams_to_create:
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_data["name"]).first()
            if existing_team:
                print(f"⚠ Team '{team_data['name']}' already exists")
                continue
            
            # Create new team
            team = Team(
                name=team_data["name"],
                sport_id=team_data["sport_id"],
                municipality=team_data["municipality"],
                country=team_data["country"]
            )
            
            try:
                db.session.add(team)
                db.session.commit()
                print(f"✓ Added team: {team.name}")
                teams_added += 1
            except Exception as e:
                db.session.rollback()
                print(f"✗ Failed to add team '{team_data['name']}': {e}")
        
        print(f"\nSuccessfully added {teams_added} teams to the database!")
        return True

if __name__ == "__main__":
    add_charleshill_teams()