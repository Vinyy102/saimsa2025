#!/usr/bin/env python3
"""
Script to add specific teams to the database.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def add_specific_teams():
    app = create_app()
    
    with app.app_context():
        # Get all available sports
        sports = Sport.query.all()
        print(f"Available sports: {[sport.name for sport in sports]}")
        
        # Teams to add with their countries
        teams_to_add = [
            {"municipality": "Johannesburg", "country": "South Africa"},
            {"municipality": "Cape Town", "country": "South Africa"},
            {"municipality": "Durban", "country": "South Africa"},
            {"municipality": "Pretoria", "country": "South Africa"},
            {"municipality": "Port Elizabeth", "country": "South Africa"},
            {"municipality": "STEVE TSHWETE LOCAL MUN.", "country": "REPUBLIC OF SOUTH AFRICA"}
        ]
        
        teams_added = 0
        teams_skipped = 0
        
        for team_info in teams_to_add:
            municipality = team_info["municipality"]
            country = team_info["country"]
            
            # Add this team for each sport (with sport-specific names to comply with UNIQUE constraint)
            for sport in sports:
                # Create a unique team name by combining municipality and sport
                unique_team_name = f"{municipality} - {sport.name}"
                
                # Check if team already exists
                existing_team = Team.query.filter_by(
                    name=unique_team_name,
                    sport_id=sport.id
                ).first()
                
                if existing_team:
                    print(f"Team '{unique_team_name}' already exists. Skipping.")
                    teams_skipped += 1
                    continue
                
                # Create the team
                team = Team(
                    name=unique_team_name,
                    municipality=municipality,
                    country=country,
                    sport_id=sport.id
                )
                
                db.session.add(team)
                teams_added += 1
                print(f"Added team: {unique_team_name}")
        
        # Commit all changes
        try:
            db.session.commit()
            print(f"\nSuccessfully added {teams_added} teams to the database.")
            if teams_skipped > 0:
                print(f"Skipped {teams_skipped} duplicate teams.")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error committing changes to database: {str(e)}")

if __name__ == "__main__":
    add_specific_teams()