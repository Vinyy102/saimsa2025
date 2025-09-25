#!/usr/bin/env python3
"""
Script to clean up duplicate teams in the database (if needed)
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Sport, Team

def cleanup_duplicate_teams():
    app = create_app()
    
    with app.app_context():
        # Get all teams ordered by name
        all_teams = Team.query.order_by(Team.name).all()
        print(f"Found {len(all_teams)} teams in database")
        
        # Track team names we've seen
        seen_names = {}
        duplicates = []
        
        for team in all_teams:
            if team.name in seen_names:
                # This is a duplicate
                duplicates.append((team, seen_names[team.name]))
                print(f"Duplicate found: {team.name}")
            else:
                seen_names[team.name] = team
        
        print(f"\nFound {len(duplicates)} duplicate teams")
        
        # Remove duplicates (keep the first one)
        removed_count = 0
        for duplicate_team, original_team in duplicates:
            print(f"Removing duplicate team: {duplicate_team.name} (ID: {duplicate_team.id})")
            db.session.delete(duplicate_team)
            removed_count += 1
        
        if duplicates:
            try:
                db.session.commit()
                print(f"\nSuccessfully removed {removed_count} duplicate teams")
            except Exception as e:
                print(f"Error removing duplicates: {e}")
                db.session.rollback()
        else:
            print("No duplicates found. Database is clean.")

if __name__ == "__main__":
    cleanup_duplicate_teams()