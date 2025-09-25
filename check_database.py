#!/usr/bin/env python3

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_database():
    """Check the current state of the database"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.models import Sport, Team, db
        
        # Get all sports
        sports = Sport.query.all()
        print("Available sports:")
        for sport in sports:
            team_count = len(Team.query.filter_by(sport_id=sport.id).all())
            print(f"  {sport.code}: {sport.name} ({team_count} teams)")
        
        # Check specific sports
        netball_sport = Sport.query.filter_by(code='netball').first()
        snooker_sport = Sport.query.filter_by(code='snooker').first()
        snooker_doubles_sport = Sport.query.filter_by(code='snooker_doubles').first()
        
        print("\nDetailed team information:")
        if netball_sport:
            netball_teams = Team.query.filter_by(sport_id=netball_sport.id).all()
            print(f"  Netball: {len(netball_teams)} teams")
            for team in netball_teams:
                print(f"    - {team.name}")
        else:
            print("  Netball: Not found")
            
        if snooker_sport:
            snooker_teams = Team.query.filter_by(sport_id=snooker_sport.id).all()
            print(f"  Snooker: {len(snooker_teams)} teams")
            for team in snooker_teams:
                print(f"    - {team.name}")
        else:
            print("  Snooker: Not found")
            
        if snooker_doubles_sport:
            snooker_doubles_teams = Team.query.filter_by(sport_id=snooker_doubles_sport.id).all()
            print(f"  Snooker Doubles: {len(snooker_doubles_teams)} teams")
            for team in snooker_doubles_teams:
                print(f"    - {team.name}")
        else:
            print("  Snooker Doubles: Not found")

if __name__ == "__main__":
    check_database()