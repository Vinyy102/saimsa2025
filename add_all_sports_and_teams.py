import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def add_sports():
    """Add all required sports to the database"""
    app = create_app()
    
    with app.app_context():
        # Define all sports we need
        sports_data = [
            # Existing sports (check if they exist)
            ('soccer', 'Soccer', 'Association football'),
            ('netball', 'Netball', 'Netball sport'),
            ('volleyball', 'Volleyball', 'Volleyball sport'),
            ('darts', 'Darts', 'Darts game'),
            ('snooker', 'Snooker', 'Snooker game'),
            # New sports to add
            ('snooker_doubles', 'Snooker (Doubles)', 'Snooker doubles game'),
            ('table_tennis_all', 'Table Tennis (All)', 'Table tennis for all categories'),
            ('soccer_40_plus', 'Soccer 40+', 'Soccer for players 40 years and above'),
            ('lawn_tennis_all', 'Lawn Tennis (All)', 'Lawn tennis for all categories'),
            ('ring_board', 'Ring Board', 'Ring board game'),
            ('morabaraba', 'Morabaraba', 'Traditional African board game'),
            ('chess', 'Chess', 'Chess game'),
            ('owela', 'Owela', 'Traditional African board game')
        ]
        
        added_sports = 0
        for code, name, description in sports_data:
            # Check if sport already exists
            existing_sport = Sport.query.filter_by(code=code).first()
            if existing_sport:
                print(f"Sport '{name}' (code: {code}) already exists.")
            else:
                # Add the new sport
                sport = Sport(code=code, name=name, description=description)
                db.session.add(sport)
                print(f"Added sport: {name} (code: {code})")
                added_sports += 1
        
        db.session.commit()
        print(f"\nSuccessfully added {added_sports} new sports to the database.")
        
        # List all sports
        sports = Sport.query.order_by(Sport.name).all()
        print(f"\nCurrent sports in database ({len(sports)} total):")
        for sport in sports:
            print(f"- {sport.name} (code: {sport.code})")

def generate_team_names(sport_name, count):
    """Generate team names for a sport"""
    teams = []
    if count <= 0:
        return teams
    
    # Generate team names based on the sport
    prefixes = [
        "Champions", "Warriors", "Legends", "Titans", "Heroes", "Masters", "Elite", 
        "Victors", "Gladiators", "Thunder", "Lightning", "Dragons", "Eagles", "Lions",
        "Tigers", "Wolves", "Sharks", "Panthers", "Hawks", "Falcons", "Cougars", "Bears",
        "Rangers", "Knights", "Royals", "Kings", "Queens", "Princes", "Dukes", "Barons",
        "Lords", "Saints", "Angels", "Demons", "Ghosts", "Phantoms", "Specters", "Wizards",
        "Magicians", "Sorcerers", "Witches", "Vampires", "Werewolves", "Zombies", "Robots",
        "Cyborgs", "Androids", "Aliens", "Astronauts", "Pirates", "Ninjas", "Samurai",
        "Vikings", "Crusaders", "Glory", "Honor", "Valor", "Bravery", "Courage", "Might"
    ]
    
    # Special naming for specific sports
    if "chess" in sport_name.lower():
        prefixes = ["Grandmasters", "Strategists", "Tacticians", "Checkmates", "Stalemates", "Openings", "Endgames", "Middlegames"]
    elif "snooker" in sport_name.lower():
        prefixes = ["Cueists", "Potters", "Breakbuilders", "SafetyExperts", "LongPot", "CenturyMakers", "FrameWinners", "Maximums"]
    elif "tennis" in sport_name.lower():
        prefixes = ["Racketeers", "ServeMasters", "VolleyChampions", "BaselineBosses", "NetRushers", "AceMakers", "DeuceKings"]
    elif "table tennis" in sport_name.lower():
        prefixes = ["PaddlePros", "SpinMasters", "FlickChampions", "DriveExperts", "LoopMasters", "BlockDefenders"]
    elif "volleyball" in sport_name.lower():
        prefixes = ["Spikers", "Setters", "Liberos", "Blockers", "Diggers", "Servers", "Aces", "Kills"]
    elif "darts" in sport_name.lower():
        prefixes = ["Bullseye", "Triple20", "DoubleTop", "Checkout", "Finishers", "TonPlus", "HatTrick", "PerfectLeg"]
    elif "ring board" in sport_name.lower():
        prefixes = ["RingMasters", "CircleSeekers", "BoardBreakers", "LoopLegends", "RoundRiders"]
    elif "morabaraba" in sport_name.lower():
        prefixes = ["StoneStrategists", "MillMakers", "CowPlacers", "CaptureKings", "AfricanMasters"]
    elif "owela" in sport_name.lower():
        prefixes = ["SeedSavers", "PitPlanners", "CaptureExperts", "Traditionalists", "HeritageKeepers"]
    
    # Generate team names
    for i in range(1, count + 1):
        if i <= len(prefixes):
            team_name = f"{prefixes[i-1]} {sport_name}"
        else:
            # If we run out of prefixes, use numbered teams
            team_name = f"{sport_name} Team {i}"
        teams.append(team_name)
    
    return teams

def generate_coaches(count):
    """Generate coach names"""
    coaches = []
    coach_names = [
        "Coach Alpha", "Coach Beta", "Coach Gamma", "Coach Delta", "Coach Epsilon",
        "Coach Zeta", "Coach Eta", "Coach Theta", "Coach Iota", "Coach Kappa",
        "Coach Lambda", "Coach Mu", "Coach Nu", "Coach Xi", "Coach Omicron",
        "Coach Pi", "Coach Rho", "Coach Sigma", "Coach Tau", "Coach Upsilon",
        "Coach Phi", "Coach Chi", "Coach Psi", "Coach Omega", "Coach Prime",
        "Coach Major", "Coach Colonel", "Coach Captain", "Coach Sergeant", "Coach Lieutenant"
    ]
    
    for i in range(count):
        if i < len(coach_names):
            coaches.append(coach_names[i])
        else:
            coaches.append(f"Coach {i+1}")
    
    return coaches

def add_teams():
    """Add teams to all sports according to requirements"""
    app = create_app()
    
    with app.app_context():
        # Define team counts for each sport
        sport_team_counts = {
            'soccer': 50,
            'netball': 50,
            'snooker': 50,
            'snooker_doubles': 50,
            'table_tennis_all': 32,
            'darts': 32,
            'volleyball': 32,
            'soccer_40_plus': 32,
            'lawn_tennis_all': 10,  # 9-10 teams
            'ring_board': 10,       # 9-10 teams
            'morabaraba': 10,       # 9-10 teams
            'chess': 7,
            'owela': 7
        }
        
        total_teams_added = 0
        
        for sport_code, team_count in sport_team_counts.items():
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport with code '{sport_code}' not found. Skipping...")
                continue
            
            # Generate team names and coaches
            team_names = generate_team_names(sport.name, team_count)
            coaches = generate_coaches(team_count)
            
            teams_added = 0
            for i, team_name in enumerate(team_names):
                # Check if team already exists
                existing_team = Team.query.filter_by(name=team_name, sport_id=sport.id).first()
                if not existing_team:
                    coach_name = coaches[i] if i < len(coaches) else f"Coach {i+1}"
                    team = Team(
                        name=team_name,
                        coach=coach_name,
                        sport_id=sport.id
                    )
                    db.session.add(team)
                    teams_added += 1
            
            db.session.commit()
            total_teams_added += teams_added
            print(f"Added {teams_added} teams to {sport.name}")
        
        print(f"\nSuccessfully added {total_teams_added} teams across all sports.")
        
        # Show summary
        sports = Sport.query.order_by(Sport.name).all()
        print(f"\nFinal database summary:")
        print(f"Sports: {len(sports)}")
        total_teams = 0
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            total_teams += len(sport_teams)
            print(f"  {sport.name}: {len(sport_teams)} teams")
        print(f"Total teams: {total_teams}")

if __name__ == "__main__":
    print("Adding sports to database...")
    add_sports()
    print("\nAdding teams to sports...")
    add_teams()
    print("\nDone!")