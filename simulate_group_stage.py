import sys
import os
from unittest.mock import Mock, patch

# Add the current directory to the path
sys.path.append(os.path.dirname(__file__))

# Import the group stage service
from app.services.group_stage_service import GroupStageService

def simulate_group_stage_generation():
    """Simulate the actual group stage generation process"""
    print("Simulating group stage generation...")
    print("=" * 40)
    
    # Test with a specific case
    team_count = 28
    sport = 'soccer'
    
    print(f"Generating group stage for {sport} with {team_count} teams")
    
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
                # Call the actual group stage generation
                result = GroupStageService.calculate_group_structure(team_count, sport)
                num_groups, group_sizes = result
                
                print(f"Group structure calculation:")
                print(f"  Number of groups: {num_groups}")
                print(f"  Group sizes: {group_sizes}")
                print(f"  Total teams: {sum(group_sizes)}")
                print(f"  Max group size: {max(group_sizes) if group_sizes else 0}")
                
                # Simulate the group assignment logic
                import random
                random.shuffle(mock_teams)  # This is what happens in the actual code
                
                groups = {}
                group_assignments = {}
                start_index = 0
                
                for group_idx in range(num_groups):
                    group_name = chr(65 + group_idx)  # A, B, C, etc.
                    group_teams = mock_teams[start_index:start_index + group_sizes[group_idx]]
                    groups[group_name] = group_teams
                    
                    for team in group_teams:
                        group_assignments[team.id] = group_name
                    
                    start_index += group_sizes[group_idx]
                
                print(f"\nGroup assignments:")
                for group_name, group_teams in groups.items():
                    team_names = [team.name for team in group_teams]
                    print(f"  Group {group_name}: {len(group_teams)} teams - {team_names}")
                    
                # Verify the distribution
                total_assigned = sum(len(teams) for teams in groups.values())
                print(f"\nVerification:")
                print(f"  Total teams assigned: {total_assigned} (should be {team_count})")
                print(f"  Number of groups: {len(groups)} (should be 8)")
                
                if total_assigned == team_count and len(groups) == 8:
                    print(f"  Status: ✓ PASS - Group stage generation working correctly")
                else:
                    print(f"  Status: ✗ FAIL - Issue with group stage generation")
                    
            except Exception as e:
                print(f"ERROR: {e}")
                print(f"  Status: ✗ FAIL - Exception occurred")

def test_knockout_calculation():
    """Test the calculation of teams that qualify for knockout stage"""
    print("\n\nTesting knockout stage qualification...")
    print("=" * 40)
    
    test_cases = [
        (28, 'soccer'),
        (14, 'netball'),
        (56, 'snooker'),
    ]
    
    for team_count, sport in test_cases:
        try:
            num_groups, group_sizes = GroupStageService.calculate_group_structure(team_count, sport)
            qualified_teams = num_groups * 2  # 2 teams per group qualify
            
            print(f"{sport.upper()} with {team_count} teams:")
            print(f"  Groups: {num_groups}")
            print(f"  Group sizes: {group_sizes}")
            print(f"  Qualified teams: {qualified_teams}")
            
            # Check if qualified teams form a power of 2
            is_power_of_2 = qualified_teams > 0 and (qualified_teams & (qualified_teams - 1)) == 0
            if is_power_of_2:
                print(f"  Power of 2: ✓ YES ({qualified_teams})")
            else:
                print(f"  Power of 2: ✗ NO ({qualified_teams})")
                
        except Exception as e:
            print(f"{sport.upper()} with {team_count} teams:")
            print(f"  ERROR: {e}")

if __name__ == "__main__":
    simulate_group_stage_generation()
    test_knockout_calculation()