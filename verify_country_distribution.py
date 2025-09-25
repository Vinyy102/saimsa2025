#!/usr/bin/env python3
"""
Script to verify country distribution across teams in the database
"""
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app
from app.models import Sport, Team

def verify_country_distribution():
    app = create_app()
    
    with app.app_context():
        # Countries to check
        countries = ["Lesotho", "Namibia", "South Africa", "Botswana", "Swaziland"]
        
        print("SAIMSA 2025 - Country Distribution Verification")
        print("=" * 60)
        
        # Get all sports
        sports = Sport.query.all()
        
        total_teams = 0
        total_with_countries = 0
        
        for sport in sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            if len(teams) == 0:
                continue
            
            # Count teams with countries
            teams_with_countries = sum(1 for team in teams if team.country)
            total_teams += len(teams)
            total_with_countries += teams_with_countries
            
            # Count by country
            country_counts = {}
            for team in teams:
                if team.country:
                    country_counts[team.country] = country_counts.get(team.country, 0) + 1
            
            print(f"\n{sport.name}:")
            print(f"  Total teams: {len(teams)}")
            print(f"  Teams with countries: {teams_with_countries}")
            
            if teams_with_countries > 0:
                print("  Country distribution:")
                for country in countries:
                    count = country_counts.get(country, 0)
                    percentage = (count / teams_with_countries) * 100 if teams_with_countries > 0 else 0
                    print(f"    {country:15}: {count:3} ({percentage:5.1f}%)")
        
        print("\n" + "=" * 60)
        print(f"Overall Statistics:")
        print(f"  Total teams in database: {total_teams}")
        print(f"  Teams with countries assigned: {total_with_countries}")
        print(f"  Coverage: {(total_with_countries/total_teams)*100:.1f}%" if total_teams > 0 else "  Coverage: 0%")

if __name__ == "__main__":
    verify_country_distribution()