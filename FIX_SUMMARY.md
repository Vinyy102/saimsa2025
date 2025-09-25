# Fix Summary: Soccer, Snooker, and Snooker Doubles Group Structure

## Issue
The soccer, snooker, and snooker doubles sports were not consistently creating exactly 8 groups as required by the project specification. Instead:
1. For snooker and snooker doubles with exactly 50 teams, the system was creating 4 groups instead of 8
2. For soccer with fewer than 16 teams, the system was creating fewer than 8 groups
3. For soccer with 40+ teams, the system was using a different approach that created 4 groups

## Root Cause
The [calculate_group_structure](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py#L118-L203) method in [app/services/group_stage_service.py](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py) had special cases that overrode the requirement for exactly 8 groups for these sports.

## Solution
We made two key changes to [app/services/group_stage_service.py](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py):

### 1. Modified [calculate_group_structure](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py#L118-L203) method
- Removed special handling for snooker and snooker doubles with exactly 50 teams
- Removed special handling for soccer with 40+ teams
- Ensured all cases for soccer, snooker, and snooker doubles now use their respective 8-group methods

### 2. Modified [_calculate_groups_for_soccer](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/app/services/group_stage_service.py#L252-L281) method
- Removed special logic for teams fewer than 16 that was creating fewer than 8 groups
- Now always creates exactly 8 groups for soccer regardless of team count

## Changes Made

### Before Fix
```python
# In calculate_group_structure method:
elif sport_code_lower == 'snooker':
    # For snooker with 50 teams, use 4 groups with 12-13 teams per group
    if total_teams == 50:
        return GroupStageService._calculate_groups_for_snooker_50_teams()
    else:
        return GroupStageService._calculate_groups_for_snooker(total_teams)
elif sport_code_lower == 'snooker_doubles':
    # For snooker doubles with 50 teams, use 4 groups with 12-13 teams per group
    if total_teams == 50:
        return GroupStageService._calculate_groups_for_snooker_doubles_50_teams()
    else:
        return GroupStageService._calculate_groups_for_snooker_doubles(total_teams)

# For soccer:
if sport_code_lower == 'soccer':
    # For soccer, check if we have 40+ teams to use special 4-group structure
    if total_teams >= 40:
        return GroupStageService._calculate_groups_for_soccer_40_plus(total_teams)
    else:
        # For soccer with fewer than 40 teams, use the standard 8 groups with max 7 teams per group
        return GroupStageService._calculate_groups_for_soccer(total_teams)

# In _calculate_groups_for_soccer method:
# For soccer with fewer than 16 teams, adjust the number of groups
if total_teams < 16:
    # Calculate minimum groups needed to have at least 2 teams per group
    min_groups = max(1, total_teams // 2)
    num_groups = min(8, min_groups)  # Cap at 8 groups
else:
    # For 16 or more teams, use exactly 8 groups
    num_groups = 8
```

### After Fix
```python
# In calculate_group_structure method:
elif sport_code_lower == 'snooker':
    # For snooker, always use the standard 8 groups with max 7 teams per group
    return GroupStageService._calculate_groups_for_snooker(total_teams)
elif sport_code_lower == 'snooker_doubles':
    # For snooker doubles, always use the standard 8 groups with max 7 teams per group
    return GroupStageService._calculate_groups_for_snooker_doubles(total_teams)

# For soccer:
if sport_code_lower == 'soccer':
    # For soccer, always use the standard 8 groups with max 7 teams per group
    return GroupStageService._calculate_groups_for_soccer(total_teams)

# In _calculate_groups_for_soccer method:
# For soccer, always create exactly 8 groups
num_groups = 8
```

## Verification
We created and ran a comprehensive test ([verify_fix.py](file:///c%3A/Users/Rafumane%20Masehle/OneDrive/Desktop/SAIMSA%202025/verify_fix.py)) that verified:
- All team counts for soccer, snooker, and snooker doubles now create exactly 8 groups
- Teams are distributed evenly across the 8 groups
- No group exceeds the maximum of 7 teams
- All teams are properly assigned to groups

## Result
All soccer, snooker, and snooker doubles tournaments now consistently create exactly 8 groups with a maximum of 7 teams per group, meeting the project specification requirements.