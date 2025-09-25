# Adding Teams, Countries, and Sports to SAIMSA Database

This document explains how to add teams, countries, and sports to the SAIMSA database.

## Available Scripts

1. `add_teams_countries_sports.py` - A template script that you can modify with your specific data
2. `add_sample_data.py` - A sample script with example data to demonstrate the format

## How to Use

### Option 1: Modify the Template Script

1. Open `add_teams_countries_sports.py` in a text editor
2. Modify the `new_sports` list to add your sports:
   ```python
   new_sports = [
       ('sport_code', 'Sport Name', 'Description of the sport'),
       # Add your sports here
   ]
   ```
3. Modify the `teams_to_add` list to add your teams:
   ```python
   teams_to_add = [
       ('sport_code', 'Team Name', 'Coach Name', 'Municipality', 'Country'),
       # Add your teams here
   ]
   ```
4. Run the script:
   ```
   python add_teams_countries_sports.py
   ```

### Option 2: Use the Sample Script

1. Review `add_sample_data.py` to see the format
2. Run the sample script to add example data:
   ```
   python add_sample_data.py
   ```

## Data Format

### Sports
Sports are defined as tuples with three elements:
- Sport code (unique identifier, e.g., 'soccer', 'basketball')
- Sport name (display name, e.g., 'Soccer', 'Basketball')
- Description (brief description of the sport)

### Teams
Teams are defined as tuples with five elements:
- Sport code (must match an existing sport code)
- Team name (unique within the sport)
- Coach name
- Municipality
- Country

## Important Notes

1. The script checks for existing sports and teams to avoid duplicates
2. Municipality, country, and sport information is stored in the Team model
3. Make sure the sport codes you use exist in the database or are added in the same script
4. Team names must be unique within each sport
5. A database migration has been created to add the municipality column to the teams table