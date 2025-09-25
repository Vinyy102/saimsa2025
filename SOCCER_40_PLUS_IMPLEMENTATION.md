# Soccer 40+ Group Structure Implementation

## Overview
This implementation modifies the tournament group generation logic to ensure that soccer tournaments with 40 or more teams generate exactly 4 groups, while maintaining backward compatibility for tournaments with fewer than 40 teams.

## Changes Made

### Backend Changes (`services/group_stage_service.py`)

#### Modified Function: `calculate_group_structure`
- Added handling for soccer tournaments with 40+ teams to use a 4-group structure
- Maintained existing behavior for soccer tournaments with under 40 teams (8 groups with max 7 teams each)
- Added new function `_calculate_groups_for_soccer_40_plus` to handle the 40+ case

#### New Function: `_calculate_groups_for_soccer_40_plus`
- Creates exactly 4 groups for soccer tournaments with 40+ teams
- Distributes teams as evenly as possible across the 4 groups
- Relaxes the 8-team maximum constraint to accommodate all teams when necessary
- Returns a tuple of (number_of_groups, list_of_group_sizes)

## Group Structure Logic

### Four-Group Approach (for 40+ teams)
- Always creates exactly 4 groups
- Distributes teams evenly across groups
- Qualified teams: 2 teams per group × 4 groups = 8 teams (power of 2)
- The 8-team maximum per group constraint is relaxed when necessary to accommodate all teams

### Eight-Group Approach (for under 40 teams)
- Continues to use the standard 8-group structure with a maximum of 7 teams per group
- Distributes teams as evenly as possible across 8 groups
- Qualified teams: 2 teams per group × 8 groups = 16 teams (power of 2)

## Examples

### Soccer 40+ Teams (4 groups)
| Total Teams | Group Structure      | Qualified Teams | Notes                            |
|-------------|----------------------|-----------------|----------------------------------|
| 40          | 4 groups of 10       | 8               | Even distribution                |
| 41          | 4 groups (11,10,10,10)| 8              | Remainder distributed            |
| 42          | 4 groups (11,11,10,10)| 8              | Remainder distributed            |
| 48          | 4 groups of 12       | 8               | Even distribution                |
| 50          | 4 groups (13,13,12,12)| 8              | Remainder distributed            |

### Soccer Under 40 Teams (8 groups)
| Total Teams | Group Structure           | Qualified Teams | Notes                            |
|-------------|---------------------------|-----------------|----------------------------------|
| 8           | 8 groups of 1             | 16              | Edge case                        |
| 14          | 8 groups (2,2,2,2,2,2,1,1)| 16              | Remainder distributed            |
| 21          | 8 groups (3,3,3,3,3,2,2,2)| 16              | Remainder distributed            |
| 28          | 8 groups (4,4,4,4,3,3,3,3)| 16              | Remainder distributed            |
| 32          | 8 groups of 4             | 16              | Even distribution                |
| 39          | 8 groups (5,5,5,5,5,5,5,4)| 16              | Remainder distributed            |

## Benefits

1. **Consistency**: Soccer now follows a clear rule - 4 groups for 40+ teams, 8 groups for under 40 teams
2. **Scalability**: Works with any number of teams (6 or more)
3. **Knockout Compatibility**: 
   - 40+ teams: Produces 8 qualified teams (power of 2) for smooth progression to knockout stage
   - Under 40 teams: Produces 16 qualified teams (power of 2) for smooth progression to knockout stage
4. **Balance**: Distributes teams as evenly as possible across groups
5. **Backward Compatibility**: Maintains existing behavior for tournaments with under 40 teams

## Implementation Details

The implementation modifies the `calculate_group_structure` method in the `GroupStageService` class to check if the sport is soccer and if the number of teams is 40 or more. If so, it calls the new `_calculate_groups_for_soccer_40_plus` method which:

1. Creates exactly 4 groups
2. Distributes teams as evenly as possible using integer division and remainder distribution
3. Does not enforce the 8-team maximum constraint to ensure all teams are accommodated

For soccer tournaments with under 40 teams, the existing `_calculate_groups_for_soccer` method is used, which:
1. Creates exactly 8 groups
2. Distributes teams as evenly as possible
3. Enforces the 7-team maximum constraint per group

## Testing

The implementation has been tested with various team counts:
- 40 teams: 4 groups of 10 teams each
- 39 teams: 8 groups with sizes [5,5,5,5,5,5,5,4]
- Other counts work as expected

The implementation correctly handles the transition at the 40-team threshold, ensuring consistent behavior on both sides of this boundary.