#!/usr/bin/env python3
"""
Test script to verify that soccer 40+ generates four groups with maximum 8 teams per group.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Let's manually test the calculation
def calculate_groups_for_soccer_40_plus(total_teams: int):
    """
    Calculate group structure specifically for soccer with 40+ teams
    with exactly 4 groups and a maximum of 8 teams per group.
    
    For teams > 32, we need to adjust since 4 groups * 8 teams = 32 max teams.
    We'll use a hybrid approach:
    - For 33-40 teams: Use 4 groups with some groups having 8 teams and others having fewer
    - For 41+ teams: This implementation may need revision as it exceeds our constraints
    """
    # For soccer 40+, always create exactly 4 groups
    num_groups = 4
    
    # If we have more than 32 teams, we can't have 4 groups with 8 teams each
    # We'll need to distribute teams as evenly as possible within the 8-team limit
    if total_teams > 32:
        # For teams > 32, we'll have to exceed 8 teams in some groups
        # Or we need to reconsider the constraint
        # Let's try to distribute as evenly as possible while keeping most groups at 8
        
        # First, fill as many groups as possible with 8 teams
        full_groups = total_teams // 8
        remaining_teams = total_teams % 8
        
        # If we can fill all 4 groups with 8 teams, do so
        if full_groups >= 4 and remaining_teams == 0:
            return 4, [8, 8, 8, 8]
        # If we have exactly 3 full groups and 1 remaining group
        elif full_groups == 3 and remaining_teams > 0:
            return 4, [8, 8, 8, remaining_teams]
        # If we have fewer than 3 full groups, distribute more evenly
        else:
            # Use the standard distribution approach but cap at 8
            base_teams_per_group = min(total_teams // num_groups, 8)
            remainder = total_teams - (base_teams_per_group * num_groups)
            
            group_sizes = []
            # Distribute base teams
            for i in range(num_groups):
                group_sizes.append(base_teams_per_group)
            
            # Distribute remainder teams, but don't exceed 8 per group
            i = 0
            while remainder > 0 and i < num_groups:
                if group_sizes[i] < 8:
                    group_sizes[i] += 1
                    remainder -= 1
                i += 1
            
            # If we still have remainder teams, we have to exceed 8 in some groups
            # This violates our constraint, so we'll raise an error
            if remainder > 0:
                raise ValueError(f"Cannot accommodate {total_teams} teams in 4 groups with maximum 8 teams per group. "
                               f"Maximum supported is 32 teams for this structure.")
            
            return num_groups, group_sizes
    
    # For 32 or fewer teams, use the standard distribution
    base_teams_per_group = total_teams // num_groups
    remainder = total_teams % num_groups
    
    group_sizes = []
    for i in range(num_groups):
        if i < remainder:
            group_sizes.append(base_teams_per_group + 1)
        else:
            group_sizes.append(base_teams_per_group)
    
    return num_groups, group_sizes

# Test cases
test_cases = [32, 33, 35, 36, 39, 40]

for teams in test_cases:
    try:
        num_groups, group_sizes = calculate_groups_for_soccer_40_plus(teams)
        print(f"{teams} teams: {num_groups} groups, sizes: {group_sizes}")
        print(f"  Sum: {sum(group_sizes)}, Max group size: {max(group_sizes)}")
    except Exception as e:
        print(f"{teams} teams: ERROR - {e}")
    print()