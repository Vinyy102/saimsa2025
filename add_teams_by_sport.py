#!/usr/bin/env python3
"""
Script to add teams to the database according to specifications:
- Soccer, netball, snooker, and snooker doubles: 50 teams each
- Soccer 40+, volleyball, volleyball female, volleyball mixed, darts, 
  table tennis male, table tennis female, and table tennis mixed doubles: 30 teams each
- Lawn tennis female, lawn tennis male, lawn tennis mixed doubles, ring board, 
  and morabaraba: 10 teams each
- Chess and owela: 7 teams each
"""
import sys
import os
import random

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app import create_app, db
from app.models import Sport, Team

# Team name templates for different sports
TEAM_NAME_TEMPLATES = {
    'soccer': ['FC {city}', 'United {city}', '{city} Rangers', '{city} Warriors', '{city} Lions'],
    'netball': ['{city} Queens', '{city} Diamonds', '{city} Stars', '{city} Thunder', '{city} Lightning'],
    'snooker': ['{city} Cue Masters', '{city} Pot Black', '{city} Snooker Club', '{city} Red & White', '{city} Balls'],
    'volleyball': ['{city} Spikers', '{city} Blockers', '{city} Setters', '{city} Aces', '{city} Spikes'],
    'darts': ['{city} Bulls Eye', '{city} Triple Twenty', '{city} Darts Club', '{city} Bullseye', '{city} Dart Throwers'],
    'table_tennis': ['{city} Paddlers', '{city} Spinners', '{city} Rubber Souls', '{city} Net Busters', '{city} Ping Pong'],
    'lawn_tennis': ['{city} Racquets', '{city} Court Kings', '{city} Net Players', '{city} Serve Masters', '{city} Grand Slams'],
    'chess': ['{city} Grand Masters', '{city} Checkmates', '{city} Pawns', '{city} Knights', '{city} Kings'],
    'owela': ['{city} Seeds', '{city} Boards', '{city} Holes', '{city} Captures', '{city} Owela Masters'],
    'morabaraba': ['{city} Mills', '{city} Cows', '{city} Corners', '{city} Pieces', '{city} Boards'],
    'ring_board': ['{city} Rings', '{city} Boards', '{city} Targets', '{city} Bulls Eye', '{city} Throwers'],
    'default': ['{city} {sport} Team', '{city} {sport} Club', '{city} {sport} Stars', '{city} {sport} Champions', '{city} {sport} Masters']
}

# Coach name templates
COACH_NAMES = [
    "John Smith", "Sarah Johnson", "Michael Brown", "Emma Davis", "James Wilson",
    "Maria Garcia", "David Miller", "Lisa Anderson", "Robert Taylor", "Jennifer Thomas",
    "William Jackson", "Elizabeth White", "Thomas Harris", "Susan Martin", "Charles Thompson",
    "Patricia Martinez", "Daniel Robinson", "Linda Clark", "Matthew Rodriguez", "Barbara Lewis",
    "Christopher Lee", "Jennifer Walker", "Andrew Hall", "Jessica Young", "Brian King",
    "Karen Wright", "Jason Lopez", "Nancy Hill", "Eric Scott", "Michelle Green",
    "Ryan Adams", "Kimberly Baker", "Jacob Gonzalez", "Rebecca Nelson", "Jonathan Carter",
    "Cynthia Mitchell", "Justin Perez", "Kathleen Roberts", "Nicholas Turner", "Amy Phillips",
    "Brandon Campbell", "Helen Parker", "Austin Evans", "Janet Edwards", "Dylan Collins",
    "Catherine Stewart", "Jose Sanchez", "Deborah Morris", "Dustin Rogers", "Rachel Reed"
]

# City names for team names
CITY_NAMES = [
    "Windhoek", "Cape Town", "Johannesburg", "Durban", "Pretoria", "Bloemfontein", "Port Elizabeth",
    "East London", "Kimberley", "Polokwane", "Pietermaritzburg", "Nelspruit", "Rustenburg", "Maseru",
    "Mbabane", "Lobamba", "Gaborone", "Francistown", "Selebi-Phikwe", "Serowe", "Mahalapye", "Kanye",
    "Lobatse", "Ramotswa", "Mogoditshane", "Kasane", "Maun", "Ghanzi", "Tshabong", "Orapa"
]

def get_team_name_template(sport_code):
    """Get team name template based on sport code"""
    if sport_code in ['soccer']:
        return TEAM_NAME_TEMPLATES['soccer']
    elif sport_code in ['netball', 'netball_40plus']:
        return TEAM_NAME_TEMPLATES['netball']
    elif sport_code in ['snooker', 'snooker_doubles']:
        return TEAM_NAME_TEMPLATES['snooker']
    elif sport_code in ['volleyball', 'volleyball_female', 'volleyball_mixed']:
        return TEAM_NAME_TEMPLATES['volleyball']
    elif sport_code in ['darts']:
        return TEAM_NAME_TEMPLATES['darts']
    elif sport_code in ['table_tennis_males', 'table_tennis_females', 'table_tennis_mixed']:
        return TEAM_NAME_TEMPLATES['table_tennis']
    elif sport_code in ['lawn_tennis_males', 'lawn_tennis_females', 'lawn_tennis_mixed']:
        return TEAM_NAME_TEMPLATES['lawn_tennis']
    elif sport_code in ['chess']:
        return TEAM_NAME_TEMPLATES['chess']
    elif sport_code in ['owela']:
        return TEAM_NAME_TEMPLATES['owela']
    elif sport_code in ['morabaraba']:
        return TEAM_NAME_TEMPLATES['morabaraba']
    elif sport_code in ['ring_board']:
        return TEAM_NAME_TEMPLATES['ring_board']
    else:
        return TEAM_NAME_TEMPLATES['default']

def generate_team_name(sport_name, sport_code):
    """Generate a unique team name for a sport"""
    templates = get_team_name_template(sport_code)
    template = random.choice(templates)
    city = random.choice(CITY_NAMES)
    
    # Replace placeholders
    team_name = template.replace('{city}', city)
    team_name = team_name.replace('{sport}', sport_name)
    
    return team_name

def add_teams_to_sport(sport, team_count):
    """Add specified number of teams to a sport"""
    print(f"Adding {team_count} teams to {sport.name}...")
    
    teams_added = 0
    for i in range(team_count):
        # Generate team name
        team_name = generate_team_name(sport.name, sport.code)
        
        # Make sure team name is unique
        attempt = 1
        original_name = team_name
        while Team.query.filter_by(name=team_name).first():
            team_name = f"{original_name} #{attempt}"
            attempt += 1
            
        # Select a random coach
        coach_name = random.choice(COACH_NAMES)
        
        # Create team
        team = Team(
            name=team_name,
            coach=coach_name,
            sport_id=sport.id
        )
        
        # Add to database
        try:
            db.session.add(team)
            teams_added += 1
        except Exception as e:
            print(f"Error adding team {team_name}: {e}")
            db.session.rollback()
            break
    
    try:
        db.session.commit()
        print(f"Successfully added {teams_added} teams to {sport.name}")
    except Exception as e:
        print(f"Error committing teams to {sport.name}: {e}")
        db.session.rollback()
    
    return teams_added

def main():
    app = create_app()
    
    with app.app_context():
        # Get all sports
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        
        # Define team counts by sport
        team_counts = {
            # 50 teams each
            'soccer': 50,
            'netball': 50,
            'snooker': 50,
            'snooker_doubles': 50,
            
            # 30 teams each
            'soccer_40plus': 30,
            'volleyball': 30,
            'volleyball_female': 30,
            'volleyball_mixed': 30,
            'darts': 30,
            'table_tennis_males': 30,
            'table_tennis_females': 30,
            'table_tennis_mixed': 30,
            
            # 10 teams each
            'lawn_tennis_females': 10,
            'lawn_tennis_males': 10,
            'lawn_tennis_mixed': 10,
            'ring_board': 10,
            'morabaraba': 10,
            
            # 7 teams each
            'chess': 7,
            'owela': 7
        }
        
        # Process each sport
        total_teams_added = 0
        for sport in sports:
            # Check if we have a specific team count for this sport
            if sport.code in team_counts:
                team_count = team_counts[sport.code]
                teams_added = add_teams_to_sport(sport, team_count)
                total_teams_added += teams_added
            else:
                print(f"No team count specified for {sport.name} (code: {sport.code}), skipping...")
        
        print(f"\nTotal teams added: {total_teams_added}")

if __name__ == "__main__":
    main()