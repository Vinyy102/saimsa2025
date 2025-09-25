#!/usr/bin/env python3
"""
Script to add all sports and teams from s.txt file to the database.
"""

import sys
import os
import pandas as pd

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Sport, Team

def create_sport_mapping():
    """Create mapping between sports in s.txt and database sport codes"""
    return {
        '10KM ROAD RUNNING': 'road_running_10km',
        '21KM ROAD RUNNING': 'road_running_21km',
        '40+ NETBALL': 'netball_40_plus',
        '40+ SOCCER': 'soccer_40_plus',
        '5KM FUN WALK': 'fun_walk_5km',
        'AEROBATHON': 'aerobathon',
        'ATHLETICS 100M (M)': 'athletics_100m_m',
        'ATHLETICS 100M(F)': 'athletics_100m_f',
        'CHESS': 'chess',
        'CYCLING': 'cycling',
        'DARTS': 'darts',
        'FISHING': 'fishing',
        'GOLF': 'golf',
        'HIKING': 'hiking',
        'LAWN TENNIS MIX': 'lawn_tennis_mix',
        'LAWN TENNIS SINGLES (F)': 'lawn_tennis_singles_f',
        'LAWN TENNIS SINGLES (M)': 'lawn_tennis_singles_m',
        'MORABA-RABA/MHELE': 'moraba_raba',
        'NETBALL': 'netball',
        'OWELA': 'owela',
        'POOL/ DOUBLES': 'pool_doubles',
        'POOL/ SINGLES': 'pool_singles',
        'RELAY': 'relay',
        'RINGBOARD': 'ringboard',
        'SOCCER': 'soccer',
        'TABLE TENNIS MIX': 'table_tennis_mix',
        'TABLE TENNIS SINGLES (F)': 'table_tennis_singles_f',
        'TABLE TENNIS SINGLES (M)': 'table_tennis_singles_m',
        'TUG OF WAR': 'tug_of_war',
        'VOLLEYBALL FEMALE': 'volleyball_female',
        'VOLLEYBALL MALE': 'volleyball_male',
        'VOLLEYBALL MIXED': 'volleyball_mixed'
    }

def add_sports_from_file():
    """Add all sports from s.txt to the database"""
    app = create_app()
    
    with app.app_context():
        print("Adding sports from s.txt...")
        print("=" * 50)
        
        # Read the s.txt file
        df = pd.read_csv('s.txt', sep='\t')
        
        # Get unique sports from the file
        unique_sports = df['Sport'].unique()
        
        # Create sport mapping
        sport_mapping = create_sport_mapping()
        
        # Track added sports
        sports_added = 0
        sports_skipped = 0
        
        # Add each sport to the database
        for sport_name in unique_sports:
            # Get the sport code from mapping
            sport_code = sport_mapping.get(sport_name, sport_name.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', ''))
            
            # Check if sport already exists
            existing_sport = Sport.query.filter_by(code=sport_code).first()
            if existing_sport:
                print(f"Sport {sport_name} ({sport_code}) already exists. Skipping.")
                sports_skipped += 1
                continue
            
            # Create new sport
            sport = Sport(
                name=sport_name.title(),
                code=sport_code,
                description=f"{sport_name} sport"
            )
            
            db.session.add(sport)
            sports_added += 1
            print(f"Added sport: {sport_name} (code: {sport_code})")
        
        # Commit changes
        db.session.commit()
        
        print(f"\nSuccessfully added {sports_added} new sports. Skipped {sports_skipped} existing sports.")

def add_teams_from_file():
    """Add all teams from s.txt to the database"""
    app = create_app()
    
    with app.app_context():
        print("\nAdding teams from s.txt...")
        print("=" * 50)
        
        # Read the s.txt file
        df = pd.read_csv('s.txt', sep='\t')
        
        # Create sport mapping
        sport_mapping = create_sport_mapping()
        
        # Track added teams
        teams_added = 0
        teams_skipped = 0
        
        # Process each row in the file
        for index, row in df.iterrows():
            municipality = row['Municipality']
            sport_name = row['Sport']
            country = row['Country']
            
            # Get the sport code from mapping
            sport_code = sport_mapping.get(sport_name, sport_name.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', ''))
            
            # Get the sport from database
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport {sport_name} not found in database. Skipping team from {municipality}.")
                teams_skipped += 1
                continue
            
            # Create team name
            team_name = f"{municipality} {sport_name}"
            
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_name, sport_id=sport.id).first()
            if existing_team:
                print(f"Team {team_name} already exists in {sport.name}. Skipping.")
                teams_skipped += 1
                continue
            
            # Create new team
            team = Team(
                name=team_name,
                sport_id=sport.id,
                country=country,
                municipality=municipality
            )
            
            db.session.add(team)
            teams_added += 1
            print(f"Added team: {team_name} to {sport.name}")
        
        # Commit changes
        db.session.commit()
        
        print(f"\nSuccessfully added {teams_added} new teams. Skipped {teams_skipped} existing teams.")

if __name__ == "__main__":
    add_sports_from_file()
    add_teams_from_file()
    print("\nAll sports and teams from s.txt have been added to the database!")