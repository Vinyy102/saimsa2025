import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Team, Sport

def display_team_country_summary():
    app = create_app()
    
    with app.app_context():
        # Define the countries
        countries = ["Namibia", "Swaziland", "Lesotho", "South Africa", "Botswana"]
        
        print("=" * 80)
        print("TEAM COUNTRY SUMMARY REPORT")
        print("=" * 80)
        
        # Get all sports ordered by name
        sports = Sport.query.order_by(Sport.name).all()
        
        # Create a table format for better visualization
        print(f"{'Country':<15} {'Total Teams':<12} {'Sports Coverage':<50}")
        print("-" * 80)
        
        total_teams_created = 0
        
        for country in countries:
            # Get all teams for this country across all sports
            country_teams = Team.query.filter(Team.country == country).all()
            total_teams_created += len(country_teams)
            
            # Count how many sports this country has teams in
            sport_ids = set(team.sport_id for team in country_teams)
            sports_covered = len(sport_ids)
            
            # Get sport names for better display
            sport_names = []
            for sport in sports:
                if sport.id in sport_ids:
                    sport_names.append(sport.name)
            
            # Format sports coverage info
            sports_info = f"{sports_covered}/{len(sports)} sports"
            
            print(f"{country:<15} {len(country_teams):<12} {sports_info:<50}")
        
        print("-" * 80)
        print(f"Total teams across all specified countries: {total_teams_created}")
        print(f"Total sports in database: {len(sports)}")
        
        # Additional detailed breakdown
        print("\n" + "=" * 80)
        print("DETAILED BREAKDOWN BY SPORT")
        print("=" * 80)
        
        print(f"{'Sport':<25} {'Total Teams':<12} ", end="")
        for country in countries:
            print(f"{country:<12}", end="")
        print()
        print("-" * (25 + 12 + (12 * len(countries))))
        
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            
            # Count teams by country for this sport
            country_counts = {}
            for team in sport_teams:
                if team.country and team.country in countries:
                    country_counts[team.country] = country_counts.get(team.country, 0) + 1
            
            print(f"{sport.name:<25} {len(sport_teams):<12} ", end="")
            for country in countries:
                count = country_counts.get(country, 0)
                print(f"{count:<12}", end="")
            print()

if __name__ == "__main__":
    display_team_country_summary()