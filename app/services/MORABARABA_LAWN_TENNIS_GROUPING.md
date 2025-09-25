# Morabaraba and Lawn Tennis Grouping Implementation

## Overview
This implementation modifies the tournament group generation logic to ensure that:
1. Morabaraba generates exactly 2 groups with a maximum of 8 teams per group
2. All Lawn Tennis variations (male, female, mixed) generate exactly 2 groups with a maximum of 8 teams per group

## Changes Made

### Backend Changes (`services/group_stage_service.py`)

#### Modified Function: `calculate_group_structure`
- Added handling for new sports that should use the 2-group structure:
  - `morabaraba`
  - `lawn_tennis_males`
  - `lawn_tennis_females`
  - `lawn_tennis_mixed`

#### New Function: `_calculate_groups_for_two_groups_max_eight`
- Creates exactly 2 groups for the specified sports
- Distributes teams as evenly as possible across the 2 groups
- Ensures no group has more than 8 teams
- Returns a tuple of (number_of_groups, list_of_group_sizes)

## Group Structure Logic

### Two-Group Approach (8 teams maximum per group)
- Always creates exactly 2 groups
- Distributes teams evenly across groups
- No group will have more than 8 teams
- Qualified teams: 2 teams per group × 2 groups = 4 teams (power of 2)
- Applied to: morabaraba, lawn_tennis_males, lawn_tennis_females, lawn_tennis_mixed

## Examples

| Total Teams | Group Structure | Qualified Teams | Notes                            |
|-------------|-----------------|-----------------|----------------------------------|
| 6           | 2 groups (3, 3) | 4               | Minimum teams                    |
| 8           | 2 groups (4, 4) | 4               | Perfect distribution             |
| 10          | 2 groups (5, 5) | 4               | Perfect distribution             |
| 12          | 2 groups (6, 6) | 4               | Perfect distribution             |
| 14          | 2 groups (7, 7) | 4               | Perfect distribution             |
| 16          | 2 groups (8, 8) | 4               | Maximum capacity                 |

## Benefits

1. **Consistency**: All specified sports now follow the same 2-group structure
2. **Scalability**: Works with team counts from 6 to 16 teams
3. **Knockout Compatibility**: Always produces 4 qualified teams (power of 2) for smooth progression to knockout stage
4. **Balance**: Distributes teams as evenly as possible across groups
5. **Constraints**: Ensures no group exceeds 8 teams for manageable competition

## Usage

When generating tournaments for morabaraba or any lawn tennis variation:
- The system will create exactly 2 groups
- Teams will be distributed as evenly as possible across the 2 groups
- No group will have more than 8 teams
- 2 teams from each group will qualify for the knockout stage (4 total)
- The knockout stage will receive exactly 4 teams (a power of 2) for smooth bracket creation