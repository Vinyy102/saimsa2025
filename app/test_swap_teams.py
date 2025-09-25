"""
Test cases for the swap teams functionality
"""
import unittest
from app import create_app, db
from app.models import Team, Tournament, Match, Sport
from app.group_stage_service import GroupStageService
from datetime import datetime

class SwapTeamsTestCase(unittest.TestCase):
    def setUp(self):
        """Set up test environment"""
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        self.client = self.app.test_client()
        db.create_all()
        
        # Create test data
        self.create_test_data()
    
    def tearDown(self):
        """Tear down test environment"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def create_test_data(self):
        """Create test sports, teams, tournament and matches"""
        # Create a sport
        self.sport = Sport(name='Test Sport', code='test')
        db.session.add(self.sport)
        db.session.commit()
        
        # Create teams
        self.team1 = Team(name='Team A', sport_id=self.sport.id)
        self.team2 = Team(name='Team B', sport_id=self.sport.id)
        self.team3 = Team(name='Team C', sport_id=self.sport.id)
        self.team4 = Team(name='Team D', sport_id=self.sport.id)
        db.session.add_all([self.team1, self.team2, self.team3, self.team4])
        db.session.commit()
        
        # Create tournament
        self.tournament = Tournament(
            name='Test Tournament',
            sport_id=self.sport.id,
            start_date=datetime.now(),
            status='active',
            created_by_id=1
        )
        db.session.add(self.tournament)
        db.session.commit()
        
        # Add teams to tournament
        self.tournament.teams.extend([self.team1, self.team2, self.team3, self.team4])
        db.session.commit()
        
        # Create matches for teams in different groups
        self.match1 = Match(
            date=datetime.now(),
            location='Test Location',
            home_team_id=self.team1.id,
            away_team_id=self.team2.id,
            status='scheduled',
            stage='group',
            group_name='Group A',
            tournament_id=self.tournament.id
        )
        
        self.match2 = Match(
            date=datetime.now(),
            location='Test Location',
            home_team_id=self.team3.id,
            away_team_id=self.team4.id,
            status='scheduled',
            stage='group',
            group_name='Group B',
            tournament_id=self.tournament.id
        )
        
        db.session.add_all([self.match1, self.match2])
        db.session.commit()
    
    def test_swap_teams_success(self):
        """Test successful team swap"""
        # Before swap, check group assignments
        self.assertEqual(self.match1.group_name, 'Group A')
        self.assertEqual(self.match2.group_name, 'Group B')
        
        # Swap teams from different groups
        result = GroupStageService.swap_teams_between_groups(
            self.team1.id, 
            self.team3.id, 
            self.tournament.id
        )
        
        # Check that swap was successful
        self.assertTrue(result['success'])
        self.assertIn('Successfully swapped teams', result['message'])
        
        # Refresh matches from database
        db.session.refresh(self.match1)
        db.session.refresh(self.match2)
        
        # After swap, teams should have swapped groups
        # Team 1 should now be in Group B (team 3's original group)
        # Team 3 should now be in Group A (team 1's original group)
        match1_team1_participation = Match.query.filter(
            ((Match.home_team_id == self.team1.id) | (Match.away_team_id == self.team1.id)) &
            (Match.tournament_id == self.tournament.id) &
            (Match.stage == 'group')
        ).first()
        
        match2_team3_participation = Match.query.filter(
            ((Match.home_team_id == self.team3.id) | (Match.away_team_id == self.team3.id)) &
            (Match.tournament_id == self.tournament.id) &
            (Match.stage == 'group')
        ).first()
        
        self.assertEqual(match1_team1_participation.group_name, 'Group B')
        self.assertEqual(match2_team3_participation.group_name, 'Group A')
    
    def test_swap_teams_same_team(self):
        """Test swapping a team with itself"""
        result = GroupStageService.swap_teams_between_groups(
            self.team1.id, 
            self.team1.id, 
            self.tournament.id
        )
        
        # Should fail
        self.assertFalse(result['success'])
        self.assertIn('Both teams must be part of the same tournament', result['message'])
    
    def test_swap_teams_nonexistent(self):
        """Test swapping with nonexistent teams"""
        result = GroupStageService.swap_teams_between_groups(
            999,  # Nonexistent team
            self.team2.id,
            self.tournament.id
        )
        
        # Should fail
        self.assertFalse(result['success'])
        self.assertIn('One or both teams not found', result['message'])

if __name__ == '__main__':
    unittest.main()