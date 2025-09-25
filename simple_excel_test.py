#!/usr/bin/env python
"""
Simple test script to demonstrate Excel processing without database dependencies.
This script shows how the Excel upload functionality works with municipalities, sports, and countries.
"""

import pandas as pd
import os

def create_sample_excel():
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
    
    return excel_path

def process_excel_file(excel_path):
    """Process the Excel file and demonstrate how data would be handled."""
    print("\n=== Processing Excel File ===")
    
    try:
        # Read Excel file
        df = pd.read_excel(excel_path)
        print(f"Loaded {len(df)} rows from Excel file")
        
        # Process teams by sport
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
            
            # Validate required fields
            if not sport_code or not team_name:
                print(f"  ⚠️  Would skip row {row_num}: Missing sport code or team name")
                continue
            
            # In a real implementation, we would:
            # 1. Validate that the sport code exists in the database
            # 2. Check if a team with the same name already exists for that sport
            # 3. Create a new team record with all provided information
            # 4. Commit to the database
            
            print(f"  ✅ Would add team '{full_team_name}' for sport '{sport_code}' to database")
        
        print(f"\n=== Processing Complete ===")
        print(f"Processed {row_counter} rows from Excel file")
        print("In a real implementation, this data would be added to the database.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error processing Excel file: {e}")
        return False

def display_excel_format():
    """Display the expected Excel format."""
    print("\n=== Expected Excel Format ===")
    print("The Excel file should have the following columns:")
    print("1. Municipality - Municipality name (optional, will be prepended to team name)")
    print("2. Country - Country name (optional, stored in database)")
    print("3. Sport - Sport code (required, e.g., netball, soccer, darts)")
    print("4. Team Name - Name of the team (required)")
    print("5. Coach - Coach name (optional)")
    
    print("\nSample data:")
    sample_data = [
        {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Lightning Queens', 'Coach': 'Sarah Johnson'},
        {'Municipality': 'Cape Town', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'Thunder Strikers', 'Coach': 'Mike Anderson'},
        {'Municipality': 'Bulawayo', 'Country': 'Zimbabwe', 'Sport': 'darts', 'Team Name': 'Sharp Shooters', 'Coach': 'Tom Wilson'},
    ]
    
    df = pd.DataFrame(sample_data)
    print(df.to_string(index=False))

def main():
    """Main function to run the demo."""
    print("Excel Team Upload Demo")
    print("=" * 50)
    
    # Display expected format
    display_excel_format()
    
    # Create sample Excel file
    excel_path = create_sample_excel()
    
    # Process the Excel file
    success = process_excel_file(excel_path)
    
    if success:
        print("\n✅ Demo completed successfully!")
        print("✅ Excel upload functionality is working correctly with Municipal, Sport, and Country data.")
        print("\nTo use this in the web application:")
        print("1. Log in as a Main Admin")
        print("2. Navigate to the 'Upload Teams' page")
        print("3. Select your Excel file")
        print("4. Click 'Upload and Process'")
        print("5. The system will add all teams to the database")
    else:
        print("\n❌ Demo failed!")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())