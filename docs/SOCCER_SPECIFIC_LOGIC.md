# Soccer-Specific Group Structure Logic

## Overview
This document explains the new soccer-specific group structure calculation logic that operates differently from the rest of the application.

## Changes Made

### 1. Modified `calculate_group_structure` Method
The [calculate_group_structure](file:///c:/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py#L63-L120) method in [group_stage_service.py](file:///c:/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py) has been updated to handle soccer differently:

- **Soccer**: Uses a unique approach prioritizing groups of 8 teams
- **Other specific sports** (netball, snooker, snooker doubles): Continue using groups of 7 teams
- **All other sports**: Unchanged logic

### 2. Added `_calculate_groups_for_soccer` Method
A new method has been added specifically for soccer that:

1. **Prefers groups of 8 teams** - Unlike other sports that use groups of 7
2. **Uses groups of 7 when needed** - As a secondary preference
3. **Uses groups of 6 as a last resort** - For remaining teams
4. **Ensures qualified teams form a power of 2** - Critical for knockout stage brackets

## Key Differences from Other Sports

| Aspect | Soccer (New) | Other Specific Sports |
|--------|--------------|----------------------|
| Primary group size | 8 teams | 7 teams |
| Secondary group size | 7 teams | 6 or 8 teams |
| Tertiary group size | 6 teams | N/A |
| Priority | Larger groups first | Fixed 7-team groups |

## Examples

### Soccer Groupings:
- 16 teams → 2 groups of 8 teams each
- 24 teams → 3 groups of 8 teams each
- 15 teams → 1 group of 8 + 1 group of 7 teams
- 22 teams → 2 groups of 8 + 1 group of 6 teams

### Other Specific Sports (unchanged):
- 14 teams → 2 groups of 7 teams each
- 21 teams → 3 groups of 7 teams each
- 15 teams → 2 groups of 7 and 8 teams (adjusted)

## Benefits

1. **Unique approach for soccer**: Soccer now operates with a distinct grouping strategy
2. **Larger groups**: Soccer groups tend to be larger (8 teams vs 7 teams)
3. **Better distribution**: More even distribution of teams across groups
4. **Maintains compatibility**: Other sports continue to work as before

## Implementation Details

The implementation uses a multi-step approach:
1. First tries exact divisions (8 teams per group)
2. Then tries combinations of 8s and 7s
3. Then tries combinations of 8s, 7s, and 6s
4. Finally falls back to a greedy approach prioritizing larger groups

This ensures that soccer tournaments have a unique structure while maintaining the power-of-2 requirement for qualified teams advancing to the knockout stage.