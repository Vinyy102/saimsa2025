import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Team, Sport

def verify_country_teams():
    app = create_app()
    
    with app.app_context():
        # Define the countries
        countries = ["Namibia", "Swaziland", "Lesotho", "South Africa", "Botswana"]
        
        # Get all sports
        sports = Sport.query.all()
        print(f"Verifying teams for {len(sports)} sports")
        
        # Track missing combinations
        missing_combinations = []
        
        for sport in sports:
            print(f"\nChecking sport: {sport.name}")
            
            # Get teams for this sport
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            
            # Count teams by country
            country_teams = {}
            for team in sport_teams:
                if team.country:
                    if team.country not in country_teams:
                        country_teams[team.country] = []
                    country_teams[team.country].append(team)
            
            # Check each required country
            for country in countries:
                if country in country_teams:
                    count = len(country_teams[country])
                    print(f"  {country}: {count} teams")
                    if count == 0:
                        missing_combinations.append(f"{sport.name} - {country}")
                else:
                    print(f"  {country}: 0 teams (MISSING!)")
                    missing_combinations.append(f"{sport.name} - {country}")
        
        # Print summary
        print("\n" + "="*50)
        print("VERIFICATION SUMMARY")
        print("="*50)
        
        if missing_combinations:
            print(f"Found {len(missing_combinations)} missing country-team combinations:")
            for combo in missing_combinations:
                print(f"  - {combo}")
        else:
            print("✅ All countries have teams in all sports!")
            print(f"✅ Verified {len(sports)} sports × {len(countries)} countries = {len(sports) * len(countries)} combinations")

if __name__ == "__main__":
    verify_country_teams()