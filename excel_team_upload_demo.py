#!/usr/bin/env python
"""
Demo script to demonstrate Excel team upload functionality with municipalities, sports, and countries.
This script creates a sample Excel file and processes it to add teams to the database.
"""

import pandas as pd
import os
import sys
from app import create_app, db
from app.models import Sport, Team

def create_sample_excel_file():
    """Create a sample Excel file with the required format."""
    print("Creating sample Excel file with Municipal, Sport, and Country data...")
    
    # Sample data with municipalities, countries, sports, team names, and coaches
    sample_data = [
        # Netball teams
        {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Lightning Queens', 'Coach': 'Sarah Johnson'},
        {'Municipality': 'Cape Town', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Storm Birds', 'Coach': 'Mike Anderson'},
        {'Municipality': 'Durban', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Ocean Waves', 'Coach': 'Lisa Williams'},
        
        # Soccer teams
        {'Municipality': 'Pretoria', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'TUKS United', 'Coach': 'Emma Davis'},
        {'Municipality': 'Bloemfontein', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'Free State Stars', 'Coach': 'James Smith'},
        {'Municipality': 'East London', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'Border Bulldogs', 'Coach': 'Robert Brown'},
        
        # Darts teams
        {'Municipality': 'Bulawayo', 'Country': 'Zimbabwe', 'Sport': 'darts', 'Team Name': 'Bullseye Masters', 'Coach': 'Chris Parker'},
        {'Municipality': 'Harare', 'Country': 'Zimbabwe', 'Sport': 'darts', 'Team Name': 'Double Trouble', 'Coach': 'Lisa Morgan'},
        
        # Volleyball teams
        {'Municipality': 'Gaborone', 'Country': 'Botswana', 'Sport': 'volleyball_female', 'Team Name': 'Desert Roses', 'Coach': 'Anna Taylor'},
        {'Municipality': 'Maseru', 'Country': 'Lesotho', 'Sport': 'volleyball_male', 'Team Name': 'Mountain Kings', 'Coach': 'David Wilson'},
    ]
    
    # Create DataFrame
    df = pd.DataFrame(sample_data)
    
    # Save to Excel file
    excel_path = os.path.join('instance', 'sample_teams_upload.xlsx')
    df.to_excel(excel_path, index=False)
    print(f"Sample Excel file created at: {excel_path}")
    
    # Display the content
    print("\nSample Excel file content:")
    print(df.to_string(index=False))
    
    return excel_path

def process_excel_file(excel_path):
    """Process the Excel file and add teams to the database."""
    app = create_app()
    
    with app.app_context():
        print("\n=== Processing Excel File ===")
        
        try:
            # Read Excel file
            df = pd.read_excel(excel_path)
            print(f"Loaded {len(df)} rows from Excel file")
            
            # Process teams by sport
            teams_added = 0
            teams_skipped = 0
            sports_processed = set()
            row_counter = 0
            
            # Expected columns: Municipality, Country, Sport, Team Name, Coach
            for index, row in df.iterrows():
                municipality = str(row.get('Municipality', '') or '').strip()
                country = str(row.get('Country', '') or '').strip()
                sport_code = str(row.get('Sport', '') or '').strip()
                team_name = str(row.get('Team Name', '') or '').strip()
                coach_name = str(row.get('Coach', '') or '').strip()
                
                # Increment row counter
                row_counter += 1
                row_num = str(row_counter)
                
                # Create a more descriptive team name if municipality is provided
                if municipality and team_name:
                    full_team_name = f"{municipality} {team_name}"
                else:
                    full_team_name = team_name
                
                print(f"\nProcessing row {row_num}:")
                print(f"  Municipality: {municipality}")
                print(f"  Country: {country}")
                print(f"  Sport: {sport_code}")
                print(f"  Team Name: {team_name}")
                print(f"  Full Team Name: {full_team_name}")
                print(f"  Coach: {coach_name}")
                
                if not sport_code or not team_name:
                    print(f"  ⚠️  Skipping row {row_num}: Missing sport code or team name")
                    teams_skipped += 1
                    continue
                
                # Validate sport exists (case-insensitive search)
                sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                if not sport:
                    # List all available sport codes for debugging
                    all_sports = [s.code for s in Sport.query.all()]
                    print(f"  ⚠️  Skipping row {row_num}: Invalid sport code '{sport_code}' for team '{full_team_name}'. Available sports: {', '.join(all_sports)}")
                    teams_skipped += 1
                    continue
                
                try:
                    # Check if team already exists for this sport
                    existing_team = Team.query.filter_by(name=full_team_name, sport_id=sport.id).first()
                    if existing_team:
                        print(f"  ℹ️  Team '{full_team_name}' already exists in {sport.name}. Skipping.")
                        teams_skipped += 1
                        continue
                    
                    # Create the team using SQLAlchemy ORM
                    team = Team(
                        name=full_team_name,
                        coach=coach_name if coach_name else None,
                        sport_id=sport.id,
                        country=country if country else None,
                        municipality=municipality if municipality else None
                    )
                    
                    db.session.add(team)
                    db.session.flush()  # Get the team ID without committing
                    
                    teams_added += 1
                    sports_processed.add(sport.name)
                    print(f"  ✅ Successfully added team '{full_team_name}' to {sport.name}")
                    
                except Exception as e:
                    print(f"  ❌ Error adding team '{full_team_name}' to {sport.name}: {e}")
                    teams_skipped += 1
                    continue
            
            # Commit all changes
            db.session.commit()
            
            print(f"\n=== Processing Complete ===")
            print(f"Successfully added {teams_added} teams to {len(sports_processed)} sports: {', '.join(sports_processed)}")
            print(f"Skipped {teams_skipped} rows")
            
            # Display summary of teams in database
            print("\n=== Database Summary ===")
            total_teams = Team.query.count()
            print(f"Total teams in database: {total_teams}")
            
            for sport_name in sports_processed:
                sport = Sport.query.filter_by(name=sport_name).first()
                if sport:
                    sport_teams = Team.query.filter_by(sport_id=sport.id).count()
                    print(f"  {sport.name}: {sport_teams} teams")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error processing Excel file: {e}")
            return False

def verify_database_content():
    """Verify the content in the database after processing."""
    app = create_app()
    
    with app.app_context():
        print("\n=== Database Verification ===")
        
        # Get all teams with their municipalities and countries
        teams = Team.query.all()
        
        print(f"Found {len(teams)} teams in the database:")
        
        # Group teams by sport
        teams_by_sport = {}
        for team in teams:
            sport_name = team.sport.name if team.sport else "Unknown Sport"
            if sport_name not in teams_by_sport:
                teams_by_sport[sport_name] = []
            teams_by_sport[sport_name].append(team)
        
        # Display teams by sport
        for sport_name, sport_teams in teams_by_sport.items():
            print(f"\n{sport_name} ({len(sport_teams)} teams):")
            for team in sport_teams:
                municipality_info = f" (Municipality: {team.municipality})" if team.municipality else ""
                country_info = f" (Country: {team.country})" if team.country else ""
                coach_info = f" (Coach: {team.coach})" if team.coach else ""
                print(f"  - {team.name}{municipality_info}{country_info}{coach_info}")

def main():
    """Main function to run the demo."""
    print("Excel Team Upload Demo")
    print("=" * 50)
    
    # Create sample Excel file
    excel_path = create_sample_excel_file()
    
    # Process the Excel file
    success = process_excel_file(excel_path)
    
    if success:
        # Verify database content
        verify_database_content()
        print("\n✅ Demo completed successfully!")
        print("✅ Excel upload functionality is working correctly with Municipal, Sport, and Country data.")
    else:
        print("\n❌ Demo failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()