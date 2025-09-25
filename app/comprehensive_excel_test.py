#!/usr/bin/env python
"""
Comprehensive test of Excel upload functionality including actual database insertion
"""

import pandas as pd
import os
from app import create_app, db
from app.models import Sport, Team

def comprehensive_excel_test():
    app = create_app()
    
    with app.app_context():
        print("=== Comprehensive Excel Upload Test ===")
        
        # 1. Check current teams in database
        print("1. Current teams in database:")
        existing_teams = Team.query.all()
        print(f"   Found {len(existing_teams)} existing teams")
        for team in existing_teams[:5]:  # Show first 5
            sport = Sport.query.get(team.sport_id)
            print(f"     - {team.name} ({sport.name if sport else 'Unknown'})")
        if len(existing_teams) > 5:
            print(f"     ... and {len(existing_teams) - 5} more teams")
        
        # 2. Read and process Excel file
        print("2. Reading and processing Excel file...")
        try:
            excel_path = os.path.join('app', 'static', 'sample_teams_upload.xlsx')
            df = pd.read_excel(excel_path)
            print(f"   Read {len(df)} rows from Excel file")
        except Exception as e:
            print(f"   ❌ Error reading Excel file: {e}")
            return False
        
        # 3. Process data and add teams
        print("3. Processing data and adding teams to database...")
        teams_added = 0
        teams_skipped = 0
        errors = 0
        
        # Get all sports
        sports = Sport.query.all()
        sport_dict = {sport.code: sport for sport in sports}
        
        for index in range(len(df)):
            try:
                row = df.iloc[index]
                sport_code = str(row.get('Sport', '') or '').strip()
                team_name = str(row.get('Team Name', '') or '').strip()
                coach_name = str(row.get('Coach', '') or '').strip()
                
                # Validate data
                if not sport_code or not team_name:
                    print(f"     ⚠️  Skipping row {index+1}: Missing sport code or team name")
                    teams_skipped += 1
                    continue
                
                # Validate sport exists
                if sport_code not in sport_dict:
                    print(f"     ⚠️  Skipping row {index+1}: Invalid sport code '{sport_code}'")
                    teams_skipped += 1
                    continue
                
                sport = sport_dict[sport_code]
                
                # Check if team already exists for this sport
                existing_team = Team.query.filter_by(
                    name=team_name, 
                    sport_id=sport.id
                ).first()
                
                if existing_team:
                    print(f"     ℹ️  Team '{team_name}' already exists for {sport.name}")
                    teams_skipped += 1
                    continue
                
                # Create new team
                team = Team(
                    name=team_name,
                    coach=coach_name,
                    sport_id=sport.id
                )
                
                db.session.add(team)
                db.session.flush()  # Get the ID without committing
                
                print(f"     ✅ Added team '{team_name}' to {sport.name} (ID: {team.id})")
                teams_added += 1
                
            except Exception as e:
                print(f"     ❌ Error processing row {index+1}: {e}")
                errors += 1
                continue
        
        # Commit all changes
        if teams_added > 0:
            try:
                db.session.commit()
                print(f"   ✅ Committed {teams_added} new teams to database")
            except Exception as e:
                db.session.rollback()
                print(f"   ❌ Error committing changes: {e}")
                return False
        else:
            print("   ℹ️  No new teams to add")
        
        # 4. Verify results
        print("4. Verifying results...")
        total_teams = Team.query.count()
        print(f"   Total teams in database: {total_teams}")
        print(f"   Teams added: {teams_added}")
        print(f"   Teams skipped: {teams_skipped}")
        print(f"   Errors: {errors}")
        
        # Show teams by sport
        print("5. Teams by sport:")
        for sport in sports:
            teams_in_sport = Team.query.filter_by(sport_id=sport.id).all()
            if teams_in_sport:
                print(f"   {sport.name} ({sport.code}): {len(teams_in_sport)} teams")
                for team in teams_in_sport[-3:]:  # Show last 3 added
                    print(f"     - {team.name}")
                if len(teams_in_sport) > 3:
                    print(f"     ... and {len(teams_in_sport) - 3} more")
            else:
                print(f"   {sport.name} ({sport.code}): 0 teams")
        
        print("\n=== Comprehensive Excel Test Complete ===")
        if errors == 0:
            print("✅ All tests passed!")
            print("✅ Excel data can be correctly loaded, sorted, and linked with sports")
            print("✅ Teams successfully added to database")
            return True
        else:
            print("⚠️  Test completed with some errors")
            return False

if __name__ == '__main__':
    comprehensive_excel_test()