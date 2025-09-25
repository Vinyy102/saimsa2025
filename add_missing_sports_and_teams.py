#!/usr/bin/env python3
"""
Script to add missing sports and teams to the database.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Team, Sport

def add_missing_sports_and_teams():
    app = create_app()
    
    with app.app_context():
        # Get current sports
        current_sports = Sport.query.all()
        current_sport_names = {sport.name.lower(): sport for sport in current_sports}
        print(f"Current sports in database: {[sport.name for sport in current_sports]}")
        
        # Data to add
        data = """CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	10KM ROAD RUNNING	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	AEROBATHON	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	ATHLETICS 100M (M)	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	ATHLETICS 100M(F)	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	NETBALL	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	POOL/ DOUBLES	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	POOL/ SINGLES	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	SOCCER	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	TABLE TENNIS MIX	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	TABLE TENNIS SINGLES (F)	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	TABLE TENNIS SINGLES (M)	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	TUG OF WAR	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	VOLLEYBALL FEMALE	BOTSWANA
CHARLESHILL/HUKUNTSI DISTRICT COUNCILS	VOLLEYBALL MIXED	BOTSWANA
GABORONE CITY COUNCIL	10KM ROAD RUNNING	BOTSWANA
GABORONE CITY COUNCIL	40+ SOCCER	BOTSWANA
GABORONE CITY COUNCIL	AEROBATHON	BOTSWANA
GABORONE CITY COUNCIL	CHESS	BOTSWANA
GABORONE CITY COUNCIL	DARTS	BOTSWANA
GABORONE CITY COUNCIL	NETBALL	BOTSWANA
GABORONE CITY COUNCIL	POOL/ DOUBLES	BOTSWANA
GABORONE CITY COUNCIL	POOL/ SINGLES	BOTSWANA
GABORONE CITY COUNCIL	SOCCER	BOTSWANA
GABORONE CITY COUNCIL	TABLE TENNIS MIX	BOTSWANA
GABORONE CITY COUNCIL	TABLE TENNIS SINGLES (F)	BOTSWANA
GABORONE CITY COUNCIL	TABLE TENNIS SINGLES (M)	BOTSWANA
GABORONE CITY COUNCIL	TUG OF WAR	BOTSWANA
GABORONE CITY COUNCIL	VOLLEYBALL FEMALE	BOTSWANA
GABORONE CITY COUNCIL	VOLLEYBALL MALE	BOTSWANA
GABORONE CITY COUNCIL	VOLLEYBALL MIXED	BOTSWANA
GHANZI DISTRICT COUNCIL	5KM FUN WALK	BOTSWANA
GHANZI DISTRICT COUNCIL	AEROBATHON	BOTSWANA
GHANZI DISTRICT COUNCIL	CHESS	BOTSWANA
GHANZI DISTRICT COUNCIL	DARTS	BOTSWANA
GHANZI DISTRICT COUNCIL	HIKING	BOTSWANA
GHANZI DISTRICT COUNCIL	NETBALL	BOTSWANA
GHANZI DISTRICT COUNCIL	SOCCER	BOTSWANA
GHANZI DISTRICT COUNCIL	TABLE TENNIS SINGLES (F)	BOTSWANA
GHANZI DISTRICT COUNCIL	TABLE TENNIS SINGLES (M)	BOTSWANA
GHANZI DISTRICT COUNCIL	TUG OF WAR	BOTSWANA
GHANZI DISTRICT COUNCIL	VOLLEYBALL MALE	BOTSWANA
GHANZI DISTRICT COUNCIL	VOLLEYBALL MIXED	BOTSWANA
GREATER GABORONE MUNICIPALITY	10KM ROAD RUNNING	BOTSWANA
GREATER GABORONE MUNICIPALITY	40+ NETBALL	BOTSWANA
GREATER GABORONE MUNICIPALITY	5KM FUN WALK	BOTSWANA
GREATER GABORONE MUNICIPALITY	ATHLETICS 100M (M)	BOTSWANA
GREATER GABORONE MUNICIPALITY	LAWN TENNIS MIX	BOTSWANA
GREATER GABORONE MUNICIPALITY	LAWN TENNIS SINGLES (F)	BOTSWANA
GREATER GABORONE MUNICIPALITY	LAWN TENNIS SINGLES (M)	BOTSWANA
GREATER GABORONE MUNICIPALITY	NETBALL	BOTSWANA
GREATER GABORONE MUNICIPALITY	POOL/ DOUBLES	BOTSWANA
GREATER GABORONE MUNICIPALITY	POOL/ SINGLES	BOTSWANA
GREATER GABORONE MUNICIPALITY	SOCCER	BOTSWANA
GREATER GABORONE MUNICIPALITY	TABLE TENNIS MIX	BOTSWANA
GREATER GABORONE MUNICIPALITY	TABLE TENNIS SINGLES (F)	BOTSWANA
GREATER GABORONE MUNICIPALITY	TABLE TENNIS SINGLES (M)	BOTSWANA
GREATER GABORONE MUNICIPALITY	TUG OF WAR	BOTSWANA
GREATER GABORONE MUNICIPALITY	VOLLEYBALL FEMALE	BOTSWANA
GREATER GABORONE MUNICIPALITY	VOLLEYBALL MALE	BOTSWANA
GREATER GABORONE MUNICIPALITY	VOLLEYBALL MIXED	BOTSWANA"""
        
        # Parse the data
        lines = data.strip().split('\n')
        
        # Collect all unique sports from the data
        sports_to_add = set()
        teams_to_add = []
        
        for line in lines:
            parts = line.split('\t')
            if len(parts) == 3:
                municipality, sport_name, country = parts
                sports_to_add.add(sport_name.strip())
                teams_to_add.append({
                    'municipality': municipality.strip(),
                    'sport_name': sport_name.strip(),
                    'country': country.strip()
                })
        
        print(f"\nSports to add: {sports_to_add}")
        print(f"Number of team entries: {len(teams_to_add)}")
        
        # Add missing sports
        sports_added = 0
        for sport_name in sports_to_add:
            if sport_name.lower() not in current_sport_names:
                # Create a code for the sport (first 3 letters + last 2 letters, uppercase)
                code = (sport_name[:3] + sport_name[-2:]).upper() if len(sport_name) >= 5 else sport_name.upper()
                # Make sure code is unique
                original_code = code
                counter = 1
                while Sport.query.filter_by(code=code).first():
                    code = original_code + str(counter)
                    counter += 1
                
                sport = Sport(
                    name=sport_name,
                    code=code,
                    description=f"Sport: {sport_name}"
                )
                db.session.add(sport)
                sports_added += 1
                print(f"Added sport: {sport_name} with code: {code}")
        
        if sports_added > 0:
            try:
                db.session.commit()
                print(f"Successfully added {sports_added} new sports.")
            except Exception as e:
                db.session.rollback()
                print(f"Error adding sports: {str(e)}")
                return
        else:
            print("No new sports to add.")
        
        # Refresh sport list after adding new sports
        current_sports = Sport.query.all()
        current_sport_names = {sport.name.lower(): sport for sport in current_sports}
        
        # Add teams
        teams_added = 0
        teams_skipped = 0
        
        for team_info in teams_to_add:
            municipality = team_info['municipality']
            sport_name = team_info['sport_name']
            country = team_info['country']
            
            # Find the sport
            sport = current_sport_names.get(sport_name.lower())
            if not sport:
                print(f"Sport '{sport_name}' not found. Skipping team: {municipality}")
                teams_skipped += 1
                continue
            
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
            
            # Print progress every 10 teams
            if teams_added % 10 == 0:
                print(f"Added {teams_added} teams so far...")
        
        # Commit all team changes
        try:
            db.session.commit()
            print(f"\nSuccessfully added {teams_added} teams to the database.")
            if teams_skipped > 0:
                print(f"Skipped {teams_skipped} entries.")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error committing teams to database: {str(e)}")

if __name__ == "__main__":
    add_missing_sports_and_teams()