#!/usr/bin/env python
"""
Test script to verify Excel upload functionality with municipalities, sports, and countries.
This test ensures that the system correctly processes Excel files with all required fields.
"""

import pandas as pd
import os
import sys
import unittest
from app import create_app, db
from app.models import Sport, Team

class TestExcelMunicipalityUpload(unittest.TestCase):
    """Test cases for Excel upload with municipality data."""
    
    def setUp(self):
        """Set up test environment."""
        self.app = create_app()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create sample sports if they don't exist
        sports_data = [
            {'code': 'netball', 'name': 'Netball'},
            {'code': 'soccer', 'name': 'Soccer'},
            {'code': 'darts', 'name': 'Darts'},
        ]
        
        for sport_data in sports_data:
            sport = Sport.query.filter_by(code=sport_data['code']).first()
            if not sport:
                sport = Sport(
                    code=sport_data['code'],
                    name=sport_data['name']
                )
                db.session.add(sport)
        
        db.session.commit()
    
    def tearDown(self):
        """Clean up test environment."""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_create_excel_with_all_fields(self):
        """Test creating Excel file with municipality, sport, and country fields."""
        # Create sample data
        test_data = [
            {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Lightning Queens', 'Coach': 'Sarah Johnson'},
            {'Municipality': 'Cape Town', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'Storm Birds', 'Coach': 'Mike Anderson'},
            {'Municipality': 'Bulawayo', 'Country': 'Zimbabwe', 'Sport': 'darts', 'Team Name': 'Bullseye Masters', 'Coach': 'Chris Parker'},
        ]
        
        # Create DataFrame
        df = pd.DataFrame(test_data)
        
        # Save to Excel
        test_file = os.path.join('instance', 'test_upload.xlsx')
        df.to_excel(test_file, index=False)
        
        # Verify file was created
        self.assertTrue(os.path.exists(test_file))
        
        # Read back and verify content
        df_read = pd.read_excel(test_file)
        self.assertEqual(len(df_read), 3)
        self.assertEqual(df_read.iloc[0]['Municipality'], 'Johannesburg')
        self.assertEqual(df_read.iloc[0]['Country'], 'South Africa')
        self.assertEqual(df_read.iloc[0]['Sport'], 'netball')
        self.assertEqual(df_read.iloc[0]['Team Name'], 'Lightning Queens')
        
        # Clean up
        os.remove(test_file)
    
    def test_process_excel_data_correctly(self):
        """Test that Excel data is processed correctly into the database."""
        # Create test Excel file
        test_data = [
            {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Lightning Queens', 'Coach': 'Sarah Johnson'},
            {'Municipality': 'Cape Town', 'Country': 'South Africa', 'Sport': 'soccer', 'Team Name': 'Storm Birds', 'Coach': 'Mike Anderson'},
        ]
        
        df = pd.DataFrame(test_data)
        test_file = os.path.join('instance', 'test_process.xlsx')
        df.to_excel(test_file, index=False)
        
        try:
            # Process the data as the route would
            df_read = pd.read_excel(test_file)
            
            teams_added = 0
            for index, row in df_read.iterrows():
                municipality = str(row.get('Municipality', '') or '').strip()
                country = str(row.get('Country', '') or '').strip()
                sport_code = str(row.get('Sport', '') or '').strip()
                team_name = str(row.get('Team Name', '') or '').strip()
                coach_name = str(row.get('Coach', '') or '').strip()
                
                # Create full team name
                if municipality and team_name:
                    full_team_name = f"{municipality} {team_name}"
                else:
                    full_team_name = team_name
                
                # Validate required fields
                if not sport_code or not team_name:
                    continue
                
                # Validate sport exists
                sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                if not sport:
                    continue
                
                # Check for existing team
                existing_team = Team.query.filter_by(name=full_team_name, sport_id=sport.id).first()
                if existing_team:
                    continue
                
                # Create team
                team = Team(
                    name=full_team_name,
                    coach=coach_name if coach_name else None,
                    sport_id=sport.id,
                    country=country if country else None,
                    municipality=municipality if municipality else None
                )
                
                db.session.add(team)
                teams_added += 1
            
            db.session.commit()
            
            # Verify teams were added correctly
            self.assertEqual(teams_added, 2)
            
            # Check first team
            team1 = Team.query.filter_by(name='Johannesburg Lightning Queens').first()
            self.assertIsNotNone(team1)
            self.assertEqual(team1.country, 'South Africa')
            self.assertEqual(team1.municipality, 'Johannesburg')
            self.assertEqual(team1.coach, 'Sarah Johnson')
            self.assertEqual(team1.sport.code, 'netball')
            
            # Check second team
            team2 = Team.query.filter_by(name='Cape Town Storm Birds').first()
            self.assertIsNotNone(team2)
            self.assertEqual(team2.country, 'South Africa')
            self.assertEqual(team2.municipality, 'Cape Town')
            self.assertEqual(team2.coach, 'Mike Anderson')
            self.assertEqual(team2.sport.code, 'soccer')
            
        finally:
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
    
    def test_handle_missing_optional_fields(self):
        """Test handling of rows with missing optional fields."""
        # Create test data with missing optional fields
        test_data = [
            # All fields present
            {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Team A', 'Coach': 'Coach A'},
            # Missing municipality
            {'Municipality': '', 'Country': 'Zimbabwe', 'Sport': 'soccer', 'Team Name': 'Team B', 'Coach': 'Coach B'},
            # Missing country
            {'Municipality': 'Durban', 'Country': '', 'Sport': 'darts', 'Team Name': 'Team C', 'Coach': 'Coach C'},
            # Missing coach
            {'Municipality': 'Pretoria', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Team D', 'Coach': ''},
            # Missing all optional fields
            {'Municipality': '', 'Country': '', 'Sport': 'soccer', 'Team Name': 'Team E', 'Coach': ''},
        ]
        
        df = pd.DataFrame(test_data)
        test_file = os.path.join('instance', 'test_missing_fields.xlsx')
        df.to_excel(test_file, index=False)
        
        try:
            # Process the data
            df_read = pd.read_excel(test_file)
            
            processed_teams = []
            for index, row in df_read.iterrows():
                municipality = str(row.get('Municipality', '') or '').strip()
                country = str(row.get('Country', '') or '').strip()
                sport_code = str(row.get('Sport', '') or '').strip()
                team_name = str(row.get('Team Name', '') or '').strip()
                coach_name = str(row.get('Coach', '') or '').strip()
                
                # Create full team name
                if municipality and team_name:
                    full_team_name = f"{municipality} {team_name}"
                else:
                    full_team_name = team_name
                
                # Validate required fields
                if not sport_code or not team_name:
                    continue
                
                # Validate sport exists
                sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                if not sport:
                    continue
                
                # Create team (in a real scenario, we'd check for duplicates)
                team = {
                    'name': full_team_name,
                    'coach': coach_name if coach_name else None,
                    'country': country if country else None,
                    'municipality': municipality if municipality else None,
                    'sport': sport.code
                }
                
                processed_teams.append(team)
            
            # Verify all rows were processed correctly
            self.assertEqual(len(processed_teams), 5)
            
            # Check teams with all fields
            team_a = next(t for t in processed_teams if t['name'] == 'Johannesburg Team A')
            self.assertEqual(team_a['country'], 'South Africa')
            self.assertEqual(team_a['municipality'], 'Johannesburg')
            self.assertEqual(team_a['coach'], 'Coach A')
            
            # Check team with missing municipality
            team_b = next(t for t in processed_teams if t['name'] == 'Team B')
            self.assertEqual(team_b['country'], 'Zimbabwe')
            self.assertIsNone(team_b['municipality'])
            self.assertEqual(team_b['coach'], 'Coach B')
            
            # Check team with missing country
            team_c = next(t for t in processed_teams if t['name'] == 'Durban Team C')
            self.assertIsNone(team_c['country'])
            self.assertEqual(team_c['municipality'], 'Durban')
            self.assertEqual(team_c['coach'], 'Coach C')
            
            # Check team with missing coach
            team_d = next(t for t in processed_teams if t['name'] == 'Pretoria Team D')
            self.assertEqual(team_d['country'], 'South Africa')
            self.assertEqual(team_d['municipality'], 'Pretoria')
            self.assertIsNone(team_d['coach'])
            
            # Check team with all optional fields missing
            team_e = next(t for t in processed_teams if t['name'] == 'Team E')
            self.assertIsNone(team_e['country'])
            self.assertIsNone(team_e['municipality'])
            self.assertIsNone(team_e['coach'])
            
        finally:
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
    
    def test_skip_invalid_sport_codes(self):
        """Test that rows with invalid sport codes are skipped."""
        # Create test data with invalid sport code
        test_data = [
            {'Municipality': 'Johannesburg', 'Country': 'South Africa', 'Sport': 'netball', 'Team Name': 'Valid Team', 'Coach': 'Coach'},
            {'Municipality': 'Cape Town', 'Country': 'South Africa', 'Sport': 'invalid_sport', 'Team Name': 'Invalid Team', 'Coach': 'Coach'},
        ]
        
        df = pd.DataFrame(test_data)
        test_file = os.path.join('instance', 'test_invalid_sport.xlsx')
        df.to_excel(test_file, index=False)
        
        try:
            # Process the data
            df_read = pd.read_excel(test_file)
            
            valid_teams = []
            invalid_teams = []
            
            for index, row in df_read.iterrows():
                sport_code = str(row.get('Sport', '') or '').strip()
                
                # Validate sport exists
                sport = Sport.query.filter(Sport.code.ilike(sport_code)).first()
                if not sport:
                    invalid_teams.append(row)
                else:
                    valid_teams.append(row)
            
            # Should have 1 valid team and 1 invalid team
            self.assertEqual(len(valid_teams), 1)
            self.assertEqual(len(invalid_teams), 1)
            
            # Check that the valid team is the netball team
            self.assertEqual(valid_teams[0]['Sport'], 'netball')
            self.assertEqual(valid_teams[0]['Team Name'], 'Valid Team')
            
            # Check that the invalid team is the one with invalid sport
            self.assertEqual(invalid_teams[0]['Sport'], 'invalid_sport')
            self.assertEqual(invalid_teams[0]['Team Name'], 'Invalid Team')
            
        finally:
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)

if __name__ == '__main__':
    unittest.main()