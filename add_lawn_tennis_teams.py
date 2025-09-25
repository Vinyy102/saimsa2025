import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app
from app.models import db, Sport, Team

def add_lawn_tennis_teams():
    app = create_app()
    
    with app.app_context():
        # Define the sports we need to add teams to
        lawn_sports = [
            'lawn_tennis_males',
            'lawn_tennis_females',
            'lawn_tennis_mixed'
        ]
        
        # Countries to distribute teams among
        countries = ['Namibia', 'South Africa', 'Lesotho', 'Swaziland', 'Botswana']
        
        # Team names for different categories
        male_team_names = [
            "AceMakers", "DeuceKings", "NetRushers", "BaselineBosses", "ServeMasters",
            "VolleyChampions", "Racketeers", "CourtCommanders", "MatchWinners", "PointScorers",
            "GameSetters", "TieBreakers", "ForehandPros", "BackhandMasters", "SmashChampions",
            "DropShotExperts", "LobMasters", "SpinDoctors", "PowerHitters", "PrecisionPlayers",
            "StrategyMasters", "TournamentChampions", "GrandSlamWinners", "OpenWinners",
            "CupHolders", "RankingLeaders", "TrainingPros", "CoachingExperts", "SkillMasters",
            "TechniqueExperts", "FormPerfection", "MentalChampions"
        ]
        
        female_team_names = [
            "AceQueens", "DeuceQueens", "NetQueens", "BaselineQueens", "ServeQueens",
            "VolleyQueens", "RacketQueens", "CourtQueens", "MatchQueens", "PointQueens",
            "GameQueens", "TieBreakQueens", "ForehandQueens", "BackhandQueens", "SmashQueens",
            "DropShotQueens", "LobQueens", "SpinQueens", "PowerQueens", "PrecisionQueens",
            "StrategyQueens", "TournamentQueens", "GrandSlamQueens", "OpenQueens",
            "CupQueens", "RankingQueens", "TrainingQueens", "CoachingQueens", "SkillQueens",
            "TechniqueQueens", "FormQueens", "MentalQueens"
        ]
        
        mixed_team_names = [
            "AceMix", "DeuceMix", "NetMix", "BaselineMix", "ServeMix",
            "VolleyMix", "RacketMix", "CourtMix", "MatchMix", "PointMix",
            "GameMix", "TieBreakMix", "ForehandMix", "BackhandMix", "SmashMix",
            "DropShotMix", "LobMix", "SpinMix", "PowerMix", "PrecisionMix",
            "StrategyMix", "TournamentMix", "GrandSlamMix", "OpenMix",
            "CupMix", "RankingMix", "TrainingMix", "CoachingMix", "SkillMix",
            "TechniqueMix", "FormMix", "MentalMix"
        ]
        
        coaches = [
            "Coach Alpha", "Coach Beta", "Coach Gamma", "Coach Delta", "Coach Epsilon",
            "Coach Zeta", "Coach Eta", "Coach Theta", "Coach Iota", "Coach Kappa",
            "Coach Lambda", "Coach Mu", "Coach Nu", "Coach Xi", "Coach Omicron",
            "Coach Pi", "Coach Rho", "Coach Sigma", "Coach Tau", "Coach Upsilon",
            "Coach Phi", "Coach Chi", "Coach Psi", "Coach Omega", "Coach Prime",
            "Coach Major", "Coach Colonel", "Coach Captain", "Coach Sergeant", "Coach Lieutenant",
            "Coach Master", "Coach Expert"
        ]
        
        total_teams_added = 0
        
        for sport_code in lawn_sports:
            # Get the sport
            sport = Sport.query.filter_by(code=sport_code).first()
            if not sport:
                print(f"Sport with code '{sport_code}' not found, skipping...")
                continue
            
            # Check existing teams
            existing_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"{sport.name}: {len(existing_teams)} existing teams")
            
            # Determine team names based on sport
            if "females" in sport_code:
                team_names = female_team_names
            elif "mixed" in sport_code:
                team_names = mixed_team_names
            else:
                team_names = male_team_names
            
            # Add teams if needed (we need 32 teams)
            teams_needed = 32 - len(existing_teams)
            if teams_needed > 0:
                print(f"  Adding {teams_needed} teams...")
                
                for i in range(teams_needed):
                    # Generate team name
                    if i < len(team_names):
                        team_name = f"{team_names[i]} {sport.name}"
                    else:
                        team_name = f"{sport.name} Team {i+1}"
                    
                    # Assign coach
                    coach_name = coaches[i] if i < len(coaches) else f"Coach {i+1}"
                    
                    # Assign country (round-robin)
                    country = countries[i % len(countries)]
                    
                    # Create team
                    team = Team(
                        name=team_name,
                        coach=coach_name,
                        sport_id=sport.id,
                        country=country
                    )
                    db.session.add(team)
                    total_teams_added += 1
                
                print(f"  Added {teams_needed} teams to {sport.name}")
            else:
                print(f"  No teams needed for {sport.name}")
        
        db.session.commit()
        print(f"\nTotal teams added: {total_teams_added}")

def verify_lawn_tennis_teams():
    app = create_app()
    
    with app.app_context():
        # Check for lawn tennis sports and their teams
        lawn_sports = Sport.query.filter(Sport.code.like('%lawn_tennis%')).all()
        print("\nVerification of Lawn Tennis teams:")
        
        for sport in lawn_sports:
            teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  {sport.name} ({sport.code}): {len(teams)} teams")
            
            # Count by country
            from collections import defaultdict
            country_counts = defaultdict(int)
            for team in teams:
                country_counts[team.country] += 1
            
            print(f"    Country distribution: {dict(country_counts)}")

if __name__ == "__main__":
    print("Adding teams to lawn tennis sports...")
    add_lawn_tennis_teams()
    print("\nVerifying teams...")
    verify_lawn_tennis_teams()
    print("\nDone!")