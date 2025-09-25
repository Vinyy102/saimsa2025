# Country-Aware Group Distribution

## Overview

This document explains the implementation of country-aware team distribution in the group stage generation. The system ensures that teams from the same country are distributed evenly across groups within each sport's tournament, preventing scenarios where multiple teams from one country are placed in the same group while other groups from the same sport tournament do not have teams from that particular country.

## Implementation Details

### The Problem

Previously, teams were assigned to groups randomly, which could result in an uneven distribution of teams from the same country across groups. For example:
- Group A: 3 teams from South Africa
- Group B: 0 teams from South Africa
- Group C: 0 teams from South Africa

This created an unfair advantage or disadvantage for teams based on their country of origin.

### The Solution

The new implementation uses a country-aware distribution algorithm that:

1. **Groups teams by country**: First, all teams are grouped based on their country attribute
2. **Prioritizes countries with more teams**: Countries with more teams are processed first to ensure proper distribution
3. **Distributes teams evenly**: For each country, teams are distributed across groups to balance representation
4. **Handles edge cases**: Properly manages scenarios where a country has more teams than groups

### Algorithm Steps

1. **Group teams by country**: Create a mapping of countries to their respective teams
2. **Sort countries by team count**: Process countries with more teams first
3. **Initialize groups**: Create empty groups based on the calculated group structure
4. **Track country distribution**: Maintain a count of how many teams from each country are in each group
5. **Distribute teams country by country**:
   - For each country, distribute teams across groups to balance representation
   - Find the group with the least number of teams from the current country
   - Add team to group if there's space
   - If group is full, find the next group with the least country representation

### Example Distribution

With 8 teams and 3 groups (sizes: [3, 3, 2]):
- South Africa: 3 teams → 1 team in each group (A, B, C)
- Botswana: 2 teams → 1 team in two different groups (A, B)
- Zimbabwe: 1 team → 1 team in one group (A)
- Namibia: 1 team → 1 team in one group (B)
- Unknown: 1 team → 1 team in one group (C)

Result:
- Group A: SA Team 1, Botswana Team 1, Zimbabwe Team 1
- Group B: SA Team 2, Botswana Team 2, Namibia Team 1
- Group C: SA Team 3, Unknown Team 1

## Benefits

1. **Fair representation**: Each country gets distributed across multiple groups
2. **Balanced competition**: No group is overloaded with teams from a single country
3. **Better tournament experience**: Teams from the same country can compete against each other in the group stage
4. **Scalable solution**: Works with any number of teams, groups, and countries

## Integration

The country-aware distribution is integrated into the `generate_group_stage` method in the `GroupStageService` class. When generating a new tournament, the system automatically uses this algorithm to distribute teams.

## Testing

Comprehensive tests verify that:
- Teams from the same country are distributed across different groups
- Edge cases with more teams than groups are handled correctly
- The distribution algorithm works with various group structures