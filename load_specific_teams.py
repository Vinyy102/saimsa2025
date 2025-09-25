#!/usr/bin/env python3

from app import create_app
from app.models import Sport, Team
from app import db

def load_teams_for_sports():
    """Load teams for specific sports"""
    
    app = create_app()
    
    with app.app_context():
        # Define the sports and number of teams to create
        sports_teams = {
            'soccer_40plus': 32,
            'netball_40plus': 32,
            'volleyball': 32,
            'volleyball_mixed': 32,
            'volleyball_female': 32,
            'darts': 32,
            'table_tennis_males': 32,
            'table_tennis_females': 32,
            'table_tennis_mixed': 32
        }
        
        # Team name templates for each sport
        team_templates = {
            'soccer_40plus': 'Soccer40+ Team {}',
            'netball_40plus': 'Netball40+ Team {}',
            'volleyball': 'Volleyball Team {}',
            'volleyball_mixed': 'Volleyball Mixed Team {}',
            'volleyball_female': 'Volleyball Female Team {}',
            'darts': 'Darts Team {}',
            'table_tennis_males': 'Table Tennis Males Team {}',
            'table_tennis_females': 'Table Tennis Females Team {}',
            'table_tennis_mixed': 'Table Tennis Mixed Team {}'
        }
        
        # Process each sport
        for sport_code, num_teams in sports_teams.items():
            # Find the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport {sport_code} not found in database")
                continue
            
            # Count existing teams for this sport
            existing_teams = Team.query.filter_by(sport_id=sport.id).count()
            print(f"Sport {sport.name} currently has {existing_teams} teams")
            
            # Calculate how many teams we need to add
            teams_to_add = max(0, num_teams - existing_teams)
            
            if teams_to_add > 0:
                print(f"Adding {teams_to_add} teams to {sport.name}")
                
                # Add teams
                for i in range(existing_teams + 1, existing_teams + teams_to_add + 1):
                    team_name = team_templates[sport_code].format(i)
                    team = Team(
                        name=team_name,
                        sport_id=sport.id
                    )
                    db.session.add(team)
                
                db.session.commit()
                print(f"Successfully added {teams_to_add} teams to {sport.name}")
            else:
                print(f"Sport {sport.name} already has {existing_teams} teams, no teams added")
        
        # Print final counts
        print("\nFinal team counts:")
        for sport_code, _ in sports_teams.items():
            sport = Sport.query.filter_by(code=sport_code).first()
            if sport:
                team_count = Team.query.filter_by(sport_id=sport.id).count()
                print(f"{sport.name}: {team_count} teams")

if __name__ == "__main__":
    load_teams_for_sports()