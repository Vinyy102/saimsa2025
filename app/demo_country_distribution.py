"""
Demonstration script for country-aware team distribution.
This script shows how the new algorithm distributes teams from the same country across groups.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from app.group_stage_service import GroupStageService

class DemoTeam:
    """Demo Team class for demonstration"""
    def __init__(self, id, name, country):
        self.id = id
        self.name = name
        self.country = country

def demonstrate_country_distribution():
    """Demonstrate country-aware distribution with various scenarios"""
    
    print("=== Country-Aware Team Distribution Demo ===\n")
    
    # Scenario 1: Basic distribution
    print("Scenario 1: Basic distribution (8 teams, 3 groups)")
    teams = [
        DemoTeam(1, "SA Lions", "South Africa"),
        DemoTeam(2, "SA Elephants", "South Africa"),
        DemoTeam(3, "SA Buffalos", "South Africa"),
        DemoTeam(4, "Botswana Zebras", "Botswana"),
        DemoTeam(5, "Botswana Giraffes", "Botswana"),
        DemoTeam(6, "Zimbabwe Hawks", "Zimbabwe"),
        DemoTeam(7, "Namibia Eagles", "Namibia"),
        DemoTeam(8, "Mozambique Sharks", "Mozambique"),
    ]
    
    num_groups = 3
    group_sizes = [3, 3, 2]
    
    groups = GroupStageService.distribute_teams_by_country(teams, num_groups, group_sizes)
    
    print(f"Distributed {len(teams)} teams across {len(groups)} groups:")
    for group_name, group_teams in groups.items():
        print(f"  Group {group_name} ({len(group_teams)} teams):")
        countries_in_group = {}
        for team in group_teams:
            country = team.country or "Unknown"
            if country not in countries_in_group:
                countries_in_group[country] = 0
            countries_in_group[country] += 1
        for team in group_teams:
            print(f"    - {team.name} ({team.country})")
        print(f"    Countries represented: {list(countries_in_group.keys())}")
    print()
    
    # Scenario 2: More complex distribution
    print("Scenario 2: Complex distribution (12 teams, 4 groups)")
    teams = [
        DemoTeam(1, "SA Lions", "South Africa"),
        DemoTeam(2, "SA Elephants", "South Africa"),
        DemoTeam(3, "SA Buffalos", "South Africa"),
        DemoTeam(4, "SA Leopards", "South Africa"),
        DemoTeam(5, "Botswana Zebras", "Botswana"),
        DemoTeam(6, "Botswana Giraffes", "Botswana"),
        DemoTeam(7, "Botswana Hyenas", "Botswana"),
        DemoTeam(8, "Zimbabwe Hawks", "Zimbabwe"),
        DemoTeam(9, "Zimbabwe Falcons", "Zimbabwe"),
        DemoTeam(10, "Namibia Eagles", "Namibia"),
        DemoTeam(11, "Mozambique Sharks", "Mozambique"),
        DemoTeam(12, "Angola Tigers", "Angola"),
    ]
    
    num_groups = 4
    group_sizes = [3, 3, 3, 3]
    
    groups = GroupStageService.distribute_teams_by_country(teams, num_groups, group_sizes)
    
    print(f"Distributed {len(teams)} teams across {len(groups)} groups:")
    for group_name, group_teams in groups.items():
        print(f"  Group {group_name} ({len(group_teams)} teams):")
        countries_in_group = {}
        for team in group_teams:
            country = team.country or "Unknown"
            if country not in countries_in_group:
                countries_in_group[country] = 0
            countries_in_group[country] += 1
        for team in group_teams:
            print(f"    - {team.name} ({team.country})")
        print(f"    Countries represented: {list(countries_in_group.keys())}")
        # Show country distribution in this group
        country_details = ", ".join([f"{country}({count})" for country, count in countries_in_group.items()])
        print(f"    Country distribution: {country_details}")
    print()
    
    # Scenario 3: Edge case - more teams from one country than groups
    print("Scenario 3: Edge case - 6 teams from one country, 4 groups")
    teams = [
        DemoTeam(1, "SA Lions", "South Africa"),
        DemoTeam(2, "SA Elephants", "South Africa"),
        DemoTeam(3, "SA Buffalos", "South Africa"),
        DemoTeam(4, "SA Leopards", "South Africa"),
        DemoTeam(5, "SA Cheetahs", "South Africa"),
        DemoTeam(6, "SA Rhinos", "South Africa"),
        DemoTeam(7, "Botswana Zebras", "Botswana"),
        DemoTeam(8, "Zimbabwe Hawks", "Zimbabwe"),
    ]
    
    num_groups = 4
    group_sizes = [2, 2, 2, 2]
    
    groups = GroupStageService.distribute_teams_by_country(teams, num_groups, group_sizes)
    
    print(f"Distributed {len(teams)} teams across {len(groups)} groups:")
    for group_name, group_teams in groups.items():
        print(f"  Group {group_name} ({len(group_teams)} teams):")
        countries_in_group = {}
        for team in group_teams:
            country = team.country or "Unknown"
            if country not in countries_in_group:
                countries_in_group[country] = 0
            countries_in_group[country] += 1
        for team in group_teams:
            print(f"    - {team.name} ({team.country})")
        print(f"    Countries represented: {list(countries_in_group.keys())}")
    print()
    
    print("=== Demo Complete ===")

if __name__ == "__main__":
    demonstrate_country_distribution()