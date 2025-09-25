import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import Team, Sport

def final_verification():
    app = create_app()
    
    with app.app_context():
        # Define the required countries
        required_countries = {"Namibia", "Swaziland", "Lesotho", "South Africa", "Botswana"}
        
        print("=" * 70)
        print("FINAL VERIFICATION: COUNTRY DISTRIBUTION IN DATABASE")
        print("=" * 70)
        
        # Get all teams and sports
        all_teams = Team.query.all()
        all_sports = Sport.query.all()
        
        print(f"Total teams in database: {len(all_teams)}")
        print(f"Total sports in database: {len(all_sports)}")
        print(f"Required countries: {', '.join(required_countries)}")
        
        # Verify all teams have countries
        teams_with_countries = [t for t in all_teams if t.country]
        teams_without_countries = [t for t in all_teams if not t.country]
        
        print(f"\nTeams with country assignments: {len(teams_with_countries)}")
        print(f"Teams without country assignments: {len(teams_without_countries)}")
        
        # Check country distribution
        country_counts = {}
        for team in teams_with_countries:
            country_counts[team.country] = country_counts.get(team.country, 0) + 1
        
        print(f"\nCountry distribution:")
        for country in sorted(country_counts.keys()):
            print(f"  {country}: {country_counts[country]} teams")
        
        # Verify that we have all required countries
        countries_in_db = set(country_counts.keys())
        missing_countries = required_countries - countries_in_db
        extra_countries = countries_in_db - required_countries
        
        if missing_countries:
            print(f"\n⚠️  Missing required countries: {', '.join(missing_countries)}")
        else:
            print(f"\n✅ All required countries are present in the database")
        
        if extra_countries:
            print(f"ℹ️  Additional countries found: {', '.join(extra_countries)}")
        
        # Check sport coverage
        print(f"\n{'='*70}")
        print("SPORT COVERAGE VERIFICATION")
        print(f"{'='*70}")
        
        sports_missing_countries = []
        
        for sport in all_sports:
            sport_teams = Team.query.filter_by(sport_id=sport.id).all()
            sport_countries = set(team.country for team in sport_teams if team.country)
            
            missing_in_sport = required_countries - sport_countries
            if missing_in_sport:
                sports_missing_countries.append((sport.name, missing_in_sport))
                print(f"⚠️  {sport.name}: Missing {', '.join(missing_in_sport)}")
            else:
                print(f"✅ {sport.name}: All required countries present")
        
        # Final summary
        print(f"\n{'='*70}")
        print("FINAL SUMMARY")
        print(f"{'='*70}")
        
        if not missing_countries and not sports_missing_countries:
            print("✅ SUCCESS: All requirements met!")
            print("✅ All specified countries (Namibia, Swaziland, Lesotho, South Africa, Botswana) are present")
            print("✅ Each sport has teams from all specified countries")
        else:
            print("❌ Some requirements not met:")
            if missing_countries:
                print(f"  - Missing countries in database: {', '.join(missing_countries)}")
            if sports_missing_countries:
                print("  - Sports missing required countries:")
                for sport_name, missing in sports_missing_countries:
                    print(f"    * {sport_name}: {', '.join(missing)}")
        
        # Additional statistics
        print(f"\n📊 Additional Statistics:")
        print(f"  - Average teams per country: {len(teams_with_countries) / len(required_countries):.1f}")
        print(f"  - Average teams per sport: {len(all_teams) / len(all_sports):.1f}")

if __name__ == "__main__":
    final_verification()