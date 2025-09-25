import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def delete_all_teams():
    """Delete all teams from the database"""
    app = create_app()
    
    with app.app_context():
        # Count teams before deletion
        team_count_before = db.session.query(Team).count()
        
        # Delete all teams
        deleted_count = db.session.query(Team).delete()
        
        # Commit the changes
        db.session.commit()
        
        print(f"Deleted {deleted_count} teams from the database.")
        print(f"Teams before deletion: {team_count_before}")
        print(f"Teams after deletion: {db.session.query(Team).count()}")
        
        return deleted_count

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

def add_test_teams():
    """Add enough teams for testing all functionalities"""
    app = create_app()
    
    with app.app_context():
        # Define team counts for testing - enough to test all tournament formats
        # Using smaller numbers for testing to ensure quick execution
        sport_team_counts = {
            'soccer': 16,          # Enough for group stage + knockout
            'netball': 16,         # Enough for group stage + knockout
            'snooker': 8,          # Enough for knockout bracket
            'snooker_doubles': 8,  # Enough for knockout bracket
            'darts': 8,            # Enough for knockout bracket
            'volleyball': 8,       # Enough for knockout bracket
            'chess': 8,            # Enough for knockout bracket
            'ring_board': 6,       # Enough for small group stage
            'morabaraba': 6,       # Enough for small group stage
            'owela': 6             # Enough for small group stage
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
        
        print(f"\nSuccessfully added {total_teams_added} teams for testing.")
        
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

def main():
    """Main function to reset and populate teams"""
    print("Resetting and populating teams for testing...")
    print("=" * 50)
    
    # Delete all teams
    print("Deleting all existing teams...")
    delete_all_teams()
    
    # Add test teams
    print("\nAdding test teams...")
    add_test_teams()
    
    print("\nDone! Database is now ready for testing.")

if __name__ == "__main__":
    main()