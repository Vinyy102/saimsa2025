import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Team, Sport

def update_teams_with_countries():
    app = create_app()
    
    with app.app_context():
        # Define the countries
        countries = ["Namibia", "Swaziland", "Lesotho", "South Africa", "Botswana"]
        
        # Get all sports
        sports = Sport.query.all()
        print(f"Found {len(sports)} sports in database")
        
        for sport in sports:
            print(f"\nProcessing sport: {sport.name}")
            
            # Get existing teams for this sport
            existing_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  Found {len(existing_teams)} existing teams")
            
            # Create a mapping of existing teams by name for easy lookup
            existing_team_names = {team.name: team for team in existing_teams}
            
            # For each country, ensure there's a team in this sport
            for country in countries:
                # Check if a team for this country already exists in this sport
                country_team_exists = False
                for team in existing_teams:
                    if team.country == country:
                        country_team_exists = True
                        break
                
                if not country_team_exists:
                    # Create a new team for this country in this sport
                    team_name = f"{country} {sport.name.capitalize()} Team"
                    # If a team with this name already exists, modify the name
                    original_name = team_name
                    counter = 1
                    while team_name in existing_team_names:
                        team_name = f"{original_name} {counter}"
                        counter += 1
                    
                    new_team = Team(
                        name=team_name,
                        coach=f"Coach from {country}",
                        sport_id=sport.id,
                        country=country
                    )
                    db.session.add(new_team)
                    print(f"  Created new team: {team_name} for {country}")
                else:
                    print(f"  Team for {country} already exists in {sport.name}")
        
        # Commit all changes
        db.session.commit()
        print("\nAll teams updated successfully!")

        # Print summary
        print("\nFinal Summary:")
        for sport in sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            print(f"  {sport.name}: {len(sport_teams)} teams")
            country_count = {}
            for team in sport_teams:
                if team.country:
                    country_count[team.country] = country_count.get(team.country, 0) + 1
            for country in countries:
                count = country_count.get(country, 0)
                print(f"    {country}: {count} teams")

if __name__ == "__main__":
    update_teams_with_countries()