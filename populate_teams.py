#!/usr/bin/env python3

import sys
import os
import random

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def populate_teams():
    """Populate the database with more teams for testing"""
    
    # Import after setting up path
    from app import create_app
    
    app = create_app()
    
    with app.app_context():
        from app.models import Sport, Team, db
        from sqlalchemy import text
        
        # Get the sports
        netball_sport = Sport.query.filter_by(code='netball').first()
        snooker_sport = Sport.query.filter_by(code='snooker').first()
        snooker_doubles_sport = Sport.query.filter_by(code='snooker_doubles').first()
        
        if not netball_sport:
            print("Netball sport not found!")
            return
            
        if not snooker_sport:
            print("Snooker sport not found!")
            return
            
        if not snooker_doubles_sport:
            print("Snooker doubles sport not found!")
            return
        
        # Check current teams
        current_netball_teams = Team.query.filter_by(sport_id=netball_sport.id).all()
        current_snooker_teams = Team.query.filter_by(sport_id=snooker_sport.id).all()
        current_snooker_doubles_teams = Team.query.filter_by(sport_id=snooker_doubles_sport.id).all()
        
        print(f"Current teams:")
        print(f"  Netball: {len(current_netball_teams)} teams")
        print(f"  Snooker: {len(current_snooker_teams)} teams")
        print(f"  Snooker Doubles: {len(current_snooker_doubles_teams)} teams")
        
        # Add more teams if needed
        teams_added = 0
        
        # Add netball teams (Netball1 to Netball40)
        for i in range(1, 41):
            # Check current count using raw SQL to avoid autoflush
            result = db.session.execute(text("SELECT COUNT(*) FROM teams WHERE sport_id = :sport_id"), {"sport_id": netball_sport.id})
            current_count = result.scalar() or 0
            
            if current_count >= 40:  # Limit to 40 teams
                break
                
            team_name = f"Netball{i}"
            
            # Check if team already exists in database using raw SQL
            while True:
                result = db.session.execute(text("SELECT id FROM teams WHERE name = :name AND sport_id = :sport_id"), 
                                          {"name": team_name, "sport_id": netball_sport.id})
                if not result.fetchone():
                    break
                i += 1
                team_name = f"Netball{i}"
            
            # Add team to database
            team = Team(name=team_name, sport_id=netball_sport.id)
            db.session.add(team)
            teams_added += 1
            print(f"Added netball team: {team_name}")
        
        # Add snooker teams (Snooker1 to Snooker40)
        for i in range(1, 41):
            # Check current count using raw SQL to avoid autoflush
            result = db.session.execute(text("SELECT COUNT(*) FROM teams WHERE sport_id = :sport_id"), {"sport_id": snooker_sport.id})
            current_count = result.scalar() or 0
            
            if current_count >= 40:  # Limit to 40 teams
                break
                
            team_name = f"Snooker{i}"
            
            # Check if team already exists in database using raw SQL
            while True:
                result = db.session.execute(text("SELECT id FROM teams WHERE name = :name AND sport_id = :sport_id"), 
                                          {"name": team_name, "sport_id": snooker_sport.id})
                if not result.fetchone():
                    break
                i += 1
                team_name = f"Snooker{i}"
            
            # Add team to database
            team = Team(name=team_name, sport_id=snooker_sport.id)
            db.session.add(team)
            teams_added += 1
            print(f"Added snooker team: {team_name}")
        
        # Add snooker doubles teams (Snooker (Doubles)1 to Snooker (Doubles)40)
        for i in range(1, 41):
            # Check current count using raw SQL to avoid autoflush
            result = db.session.execute(text("SELECT COUNT(*) FROM teams WHERE sport_id = :sport_id"), {"sport_id": snooker_doubles_sport.id})
            current_count = result.scalar() or 0
            
            if current_count >= 40:  # Limit to 40 teams
                break
                
            team_name = f"Snooker (Doubles){i}"
            
            # Check if team already exists in database using raw SQL
            while True:
                result = db.session.execute(text("SELECT id FROM teams WHERE name = :name AND sport_id = :sport_id"), 
                                          {"name": team_name, "sport_id": snooker_doubles_sport.id})
                if not result.fetchone():
                    break
                i += 1
                team_name = f"Snooker (Doubles){i}"
            
            # Add team to database
            team = Team(name=team_name, sport_id=snooker_doubles_sport.id)
            db.session.add(team)
            teams_added += 1
            print(f"Added snooker doubles team: {team_name}")
        
        try:
            # Commit changes
            db.session.commit()
            
            # Check final counts
            final_netball_teams = Team.query.filter_by(sport_id=netball_sport.id).all()
            final_snooker_teams = Team.query.filter_by(sport_id=snooker_sport.id).all()
            final_snooker_doubles_teams = Team.query.filter_by(sport_id=snooker_doubles_sport.id).all()
            
            print(f"\nAfter population:")
            print(f"  Netball: {len(final_netball_teams)} teams")
            print(f"  Snooker: {len(final_snooker_teams)} teams")
            print(f"  Snooker Doubles: {len(final_snooker_doubles_teams)} teams")
            print(f"\nAdded {teams_added} new teams to the database.")
            
        except Exception as e:
            db.session.rollback()
            print(f"Error adding teams: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    populate_teams()