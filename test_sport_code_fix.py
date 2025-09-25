import sys
import os
from unittest.mock import Mock, patch

# Add the current directory to the path
sys.path.append(os.path.dirname(__file__))

# Import the group stage service
from app.services.group_stage_service import GroupStageService
from app.services.tournament_service import TournamentService

def test_sport_code_fix():
    """Test that the sport_code parameter is properly passed through"""
    print("Testing sport code fix...")
    print("=" * 30)
    
    # Test with a specific sport
    team_count = 28
    sport_code = 'soccer'
    
    print(f"Testing {sport_code} with {team_count} teams")
    
    # Create mock team objects
    mock_teams = []
    for i in range(team_count):
        mock_team = Mock()
        mock_team.id = i + 1
        mock_team.name = f"Team {i + 1}"
        mock_teams.append(mock_team)
    
    # Mock the database query
    with patch('app.services.group_stage_service.Team') as mock_team_class:
        mock_team_class.query.filter().all.return_value = mock_teams
        
        # Mock the database session
        with patch('app.services.group_stage_service.db') as mock_db:
            mock_db.session.add = Mock()
            mock_db.session.commit = Mock()
            mock_db.session.flush = Mock()
            
            try:
                # Test the group stage service directly with sport_code
                result = GroupStageService.calculate_group_structure(team_count, sport_code)
                num_groups, group_sizes = result
                
                print(f"Direct service call:")
                print(f"  Number of groups: {num_groups}")
                print(f"  Group sizes: {group_sizes}")
                print(f"  Total teams: {sum(group_sizes)}")
                print(f"  Max group size: {max(group_sizes) if group_sizes else 0}")
                
                if num_groups == 8 and sum(group_sizes) == team_count:
                    print(f"  Status: ✓ PASS - Sport code handling working correctly")
                else:
                    print(f"  Status: ✗ FAIL - Issue with sport code handling")
                    
            except Exception as e:
                print(f"ERROR in direct service call: {e}")
                print(f"  Status: ✗ FAIL - Exception occurred")

if __name__ == "__main__":
    test_sport_code_fix()