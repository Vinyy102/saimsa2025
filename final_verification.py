#!/usr/bin/env python3
"""
Final verification script to confirm all data was imported correctly
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Team, Sport

def final_verification():
    app = create_app()
    
    with app.app_context():
        total_teams = Team.query.count()
        total_sports = Sport.query.count()
        
        print("FINAL VERIFICATION RESULTS")
        print("=" * 30)
        print(f"Total teams in database: {total_teams}")
        print(f"Total sports in database: {total_sports}")
        
        # Check a few specific examples
        print("\nSample data verification:")
        print("-" * 25)
        
        # Check CHARLESHILL teams
        charleshill_teams = Team.query.filter(Team.name.like('%CHARLESHILL%')).all()
        print(f"CHARLESHILL/HUKUNTSI teams: {len(charleshill_teams)}")
        for team in charleshill_teams[:3]:
            sport = Sport.query.get(team.sport_id)
            print(f"  - {team.name} ({sport.name if sport else 'Unknown'})")
        
        # Check different countries
        print("\nCountry distribution:")
        print("-" * 20)
        countries = Team.query.with_entities(Team.country).distinct().all()
        for country in countries:
            if country[0]:  # Skip None values
                count = Team.query.filter_by(country=country[0]).count()
                print(f"  {country[0]}: {count} teams")
        
        # Check sports with most teams
        print("\nSports with most teams:")
        print("-" * 22)
        sports = Sport.query.all()
        sport_team_counts = []
        for sport in sports:
            count = Team.query.filter_by(sport_id=sport.id).count()
            sport_team_counts.append((sport.name, count))
        
        # Sort by count descending
        sport_team_counts.sort(key=lambda x: x[1], reverse=True)
        
        for sport_name, count in sport_team_counts[:10]:
            print(f"  {sport_name}: {count} teams")

if __name__ == "__main__":
    final_verification()