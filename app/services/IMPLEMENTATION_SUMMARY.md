# Mixed Group Structure Implementation Summary

## Overview
This implementation modifies the tournament group generation logic to create groups with 7 teams for specific teams while keeping 4 teams per group for others. This approach provides a better tournament structure for larger tournaments while maintaining compatibility with smaller ones.

## Changes Made

### 1. Frontend Changes (`templates/matches/group_stage.html`)

#### New Function: `calculateMixedGroupStructure`
- Replaced the old `calculateGroupCount` function with a more sophisticated approach
- Creates groups with 7 teams as the primary size
- Uses 4-team groups as a fallback for smaller tournaments
- Handles remainders efficiently to avoid very small groups

#### Modified Function: `generateGroups`
- Updated to use the new mixed group structure calculation
- Creates groups based on the calculated structure rather than a fixed algorithm

### 2. Backend Changes (`services/group_stage_service.py`)

#### Modified Function: `calculate_group_structure`
- Added a new mixed group calculation approach that prioritizes 7-team groups
- Maintains backward compatibility for specific sports (soccer, netball, snooker, etc.)
- Uses the new `_calculate_mixed_groups` method for general tournaments
- Added specific handling for morabaraba, ring_board, and lawn tennis variations with exactly 2 groups
- Added specific handling for volleyball, darts, and table tennis variations with exactly 4 groups
- Added specific handling for chess with exactly 1 group (round-robin)

#### New Function: `_calculate_mixed_groups`
- Calculates group structures with preference for 7-team groups
- Falls back to 4-team groups when 7-team groups aren't feasible
- Handles edge cases for small team counts (1-6 teams)
- Ensures all teams are assigned to a group

#### New Function: `_calculate_groups_for_two_groups_max_eight`
- Creates exactly 2 groups for morabaraba, ring_board, and lawn tennis variations
- Distributes teams as evenly as possible across the 2 groups
- Ensures no group has more than 8 teams
- Returns a tuple of (number_of_groups, list_of_group_sizes)

#### New Function: `_calculate_groups_for_four_groups_max_eight`
- Creates exactly 4 groups for volleyball, darts, and table tennis variations
- Distributes teams as evenly as possible across the 4 groups
- Ensures no group has more than 8 teams
- Returns a tuple of (number_of_groups, list_of_group_sizes)

#### New Function: `_calculate_groups_for_single_group`
- Creates exactly 1 group for chess (round-robin format)
- All teams participate in a single round-robin tournament
- Returns a tuple of (number_of_groups, list_of_group_sizes) where number_of_groups is always 1

## Group Structure Logic

### Primary Approach (7-Team Groups)
- For tournaments with 7 or more teams, prioritize creating groups of 7 teams
- If the remainder after dividing by 7 is 4 or more, create an additional group
- If the remainder is less than 4, add those teams to the last 7-team group

### Fallback Approach (4-Team Groups)
- For tournaments that can't form 7-team groups, use 4-team groups
- For teams that are multiples of 4, create equal-sized groups of 4
- For other cases, use a mix of 3-team and 4-team groups

### Specialized Approaches
- **Single-Group Sports** (chess): Exactly 1 group (round-robin)
- **Two-Group Sports** (morabaraba, ring_board, lawn tennis variations): Exactly 2 groups with max 8 teams each
- **Four-Group Sports** (volleyball, darts, table tennis variations): Exactly 4 groups with max 8 teams each
- **Eight-Group Sports** (soccer, netball, snooker, snooker doubles): Exactly 8 groups with max 7 teams each

### Edge Cases
- For 1-6 teams, create a single group with all teams
- For teams that are multiples of 3, create equal-sized groups of 3

## Examples

| Total Teams | Group Structure           | Notes                            |
|-------------|---------------------------|----------------------------------|
| 6           | 1 group of 6              | Edge case                        |
| 7           | 1 group of 7              | Perfect fit                      |
| 8           | 1 group of 8              | Remainder added to group         |
| 14          | 2 groups of 7             | Perfect division                 |
| 15          | 2 groups (7, 8)           | Remainder forms new group        |
| 21          | 3 groups of 7             | Perfect division                 |
| 22          | 3 groups (7, 7, 8)        | Remainder forms new group        |
| 25          | 4 groups (7, 7, 7, 4)     | Remainder forms new group        |
| 30          | 4 groups (7, 7, 7, 9)     | Remainder added to last group    |

## Usage

When users click the "Generate Groups" button in the tournament interface, the system will now:
1. Calculate the optimal group structure using the new mixed approach
2. Create groups with 7 teams where possible
3. Use 4-team groups as a fallback for smaller tournaments
4. Apply specialized grouping for specific sports:
   - Chess: 1 group (round-robin)
   - Morabaraba, ring_board, and lawn tennis: 2 groups max 8 teams each
   - Volleyball, darts, table tennis: 4 groups max 8 teams each
   - Soccer, netball, snooker: 8 groups max 7 teams each
5. Distribute teams evenly across groups
6. Ensure all teams are assigned to exactly one group