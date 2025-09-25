# Four-Group Sports Implementation

## Overview
This implementation modifies the tournament group generation logic to ensure that:
1. Specific sports (volleyball, darts, table tennis variations) generate exactly 4 groups with a maximum of 8 teams per group
2. Netball with 40+ teams uses the same 4-group structure with a maximum of 8 teams per group
3. Netball with under 40 teams continues to use the standard 8-group structure with a maximum of 7 teams per group

## Changes Made

### Backend Changes (`services/group_stage_service.py`)

#### Modified Function: `calculate_group_structure`
- Added handling for new sports that should use the 4-group structure:
  - `volleyball`
  - `volleyball_male`
  - `volleyball_female`
  - `volleyball_mixed`
  - `darts`
  - `table_tennis_males`
  - `table_tennis_females`
  - `table_tennis_mixed`
  - `netball` with 40+ teams (new behavior)
  - `netball` with under 40 teams continues with standard 8-group structure

#### New Function: `_calculate_groups_for_four_groups_max_eight`
- Creates exactly 4 groups for the specified sports
- Distributes teams as evenly as possible across the 4 groups
- Ensures no group has more than 8 teams
- Returns a tuple of (number_of_groups, list_of_group_sizes)

## Group Structure Logic

### Four-Group Approach (8 teams maximum per group)
- Always creates exactly 4 groups
- Distributes teams evenly across groups
- No group will have more than 8 teams
- Qualified teams: 2 teams per group × 4 groups = 8 teams (power of 2)
- Applied to: volleyball, darts, table tennis variations, and netball with 40+ teams

## Examples

| Total Teams | Group Structure     | Qualified Teams | Notes                            |
|-------------|---------------------|-----------------|----------------------------------|
| 8           | 4 groups of 2       | 8               | Perfect distribution             |
| 10          | 4 groups (3,3,2,2)  | 8               | Remainder distributed            |
| 15          | 4 groups (4,4,4,3)  | 8               | Remainder distributed            |
| 16          | 4 groups of 4       | 8               | Perfect distribution             |
| 20          | 4 groups of 5       | 8               | Perfect distribution             |
| 24          | 4 groups of 6       | 8               | Perfect distribution             |
| 28          | 4 groups of 7       | 8               | Perfect distribution             |
| 30          | 4 groups (8,8,7,7)  | 8               | Remainder distributed            |
| 32          | 4 groups of 8       | 8               | Maximum capacity                 |

Note: Netball under 40 teams will continue using the 8-group structure. For example, 32 netball teams would normally be distributed as 8 groups of 4 teams each.

## Benefits

1. **Consistency**: All specified sports now follow the same 4-group structure
2. **Scalability**: Works with team counts from 6 to 32 teams
3. **Knockout Compatibility**: Always produces 8 qualified teams (power of 2) for smooth progression to knockout stage
4. **Balance**: Distributes teams as evenly as possible across groups
5. **Constraints**: Ensures no group exceeds 8 teams for manageable competition

## Usage

When generating tournaments:
- For volleyball, darts, or table tennis variations: the system will create exactly 4 groups
- For netball with under 40 teams: the system will continue to use the standard 8-group structure
- For netball with 40+ teams: the system will use the 4-group structure (new behavior)
1. Create exactly 4 groups
2. Distribute teams evenly across groups
3. Ensure no group has more than 8 teams
4. Allow 2 teams from each group to qualify for the knockout stage (8 total)
5. Maintain compatibility with the existing knockout bracket system