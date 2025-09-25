#!/usr/bin/env python3
"""
Debug script to see what's happening with soccer 40+ group calculation.
"""

import sys
import os

# Add the current directory to the path so we can import the service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Let's manually test the calculation
def calculate_groups_for_four_groups_max_eight(total_teams: int):
    """
    Calculate group structure specifically for volleyball, darts, and table tennis variations
    with exactly 4 groups and a maximum of 8 teams per group.
    """
    # For these sports, always create exactly 4 groups
    num_groups = 4
    
    # Calculate how many teams per group, distributing as evenly as possible
    base_teams_per_group = total_teams // num_groups
    remainder = total_teams % num_groups
    
    # Create group sizes - distribute remainder teams across first groups
    group_sizes = []
    for i in range(num_groups):
        if i < remainder:
            group_sizes.append(base_teams_per_group + 1)
        else:
            group_sizes.append(base_teams_per_group)
    
    # Ensure no group has more than 8 teams
    if max(group_sizes) > 8:
        raise ValueError("Cannot create groups with more than 8 teams for this sport")
    
    return num_groups, group_sizes

# Test with 40 teams
try:
    num_groups, group_sizes = calculate_groups_for_four_groups_max_eight(40)
    print(f"40 teams: {num_groups} groups, sizes: {group_sizes}")
    print(f"Max group size: {max(group_sizes)}")
except Exception as e:
    print(f"Error with 40 teams: {e}")

# Test with 64 teams
try:
    num_groups, group_sizes = calculate_groups_for_four_groups_max_eight(64)
    print(f"64 teams: {num_groups} groups, sizes: {group_sizes}")
    print(f"Max group size: {max(group_sizes)}")
except Exception as e:
    print(f"Error with 64 teams: {e}")

# Let's see what the actual calculation produces
print("\nDetailed calculation for 40 teams:")
total_teams = 40
num_groups = 4
base_teams_per_group = total_teams // num_groups
remainder = total_teams % num_groups
print(f"Base teams per group: {base_teams_per_group}")
print(f"Remainder: {remainder}")

group_sizes = []
for i in range(num_groups):
    if i < remainder:
        group_sizes.append(base_teams_per_group + 1)
    else:
        group_sizes.append(base_teams_per_group)
        
print(f"Group sizes: {group_sizes}")
print(f"Sum of group sizes: {sum(group_sizes)}")
print(f"Max group size: {max(group_sizes)}")