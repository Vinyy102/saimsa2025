#!/usr/bin/env python3
"""
Script to distribute countries evenly across teams in the database.
Countries to distribute: Lesotho, Namibia, South Africa, Botswana, and Swaziland
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Sport, Team

def distribute_countries():
    app = create_app()
    
    with app.app_context():
        # Countries to distribute
        countries = ["Lesotho", "Namibia", "South Africa", "Botswana", "Swaziland"]
        
        # Get all sports
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        
        total_teams_updated = 0
        
        # Process each sport
        for sport in sports:
            # Get all teams for this sport
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"\nProcessing {sport.name}: {len(teams)} teams")
            
            if len(teams) == 0:
                print(f"  No teams found for {sport.name}, skipping...")
                continue
            
            # Distribute countries evenly across teams
            teams_updated = 0
            for i, team in enumerate(teams):
                # Assign country based on team index
                country_index = i % len(countries)
                country = countries[country_index]
                
                # Update team with country
                team.country = country
                teams_updated += 1
            
            # Commit changes for this sport
            try:
                db.session.commit()
                print(f"  Updated {teams_updated} teams with countries")
                total_teams_updated += teams_updated
            except Exception as e:
                print(f"  Error updating teams for {sport.name}: {e}")
                db.session.rollback()
        
        print(f"\nTotal teams updated with countries: {total_teams_updated}")

def verify_distribution():
    app = create_app()
    
    with app.app_context():
        # Countries to check
        countries = ["Lesotho", "Namibia", "South Africa", "Botswana", "Swaziland"]
        
        # Get all sports
        sports = Sport.query.all()
        print(f"\n\nVerification of Country Distribution:")
        print("=" * 50)
        
        total_teams = 0
        for sport in sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            if len(teams) == 0:
                continue
                
            print(f"\n{sport.name}: {len(teams)} teams")
            country_counts = {}
            for team in teams:
                if team.country:
                    country_counts[team.country] = country_counts.get(team.country, 0) + 1
                    total_teams += 1
            
            # Display country distribution for this sport
            for country in countries:
                count = country_counts.get(country, 0)
                print(f"  {country:15}: {count:3} teams")
        
        print(f"\nTotal teams with countries: {total_teams}")

if __name__ == "__main__":
    print("Distributing countries to teams...")
    distribute_countries()
    
    print("\nVerifying distribution...")
    verify_distribution()