# Team Deletion Feature

## Overview
This feature allows administrators to delete teams from group standings and tournaments, including automatically removing all associated matches.

## New Functionality Added

### 1. Backend Service Methods
The following methods were already available in `GroupStageService`:

1. `delete_team_and_matches(team_id)` - Deletes a team and all its matches from the entire system
2. `remove_team_from_tournament(team_id, tournament_id)` - Removes a team from a specific tournament and deletes its matches in that tournament

### 2. New API Endpoints
Created in `team_deletion_routes.py`:

1. **DELETE** `/api/group/team/<int:team_id>`
   - Deletes a team and all its matches from the system
   - Returns JSON with success status and count of deleted matches

2. **DELETE** `/api/group/tournament/<int:tournament_id>/team/<int:team_id>`
   - Removes a team from a specific tournament and deletes its matches in that tournament
   - Returns JSON with success status and count of deleted matches

3. **DELETE** `/api/group/standings/team/<int:team_id>`
   - Alias for deleting a team from group standings
   - Returns JSON with success status and count of deleted matches

### 3. New Service Method
Added to `GroupStageService`:

1. `delete_team_from_group_standings(team_id)` - Convenience method that aliases `delete_team_and_matches`

## Usage Examples

### Frontend Integration
To delete a team from group standings:
```javascript
// Delete a team and all its matches
fetch('/api/group/team/123', {
    method: 'DELETE'
})
.then(response => response.json())
.then(data => {
    if (data.success) {
        console.log(`Deleted team and ${data.deleted_matches} matches`);
        // Refresh the group standings display
        location.reload();
    } else {
        console.error('Failed to delete team:', data.message);
    }
});
```

### Backend Usage
```python
from app.services.group_stage_service import GroupStageService

# Delete a team and all its matches
result = GroupStageService.delete_team_and_matches(team_id=123)
if result['success']:
    print(f"Deleted team {result['team_name']} and {result['deleted_matches']} matches")
else:
    print(f"Error: {result['message']}")
```

## Implementation Details

### Database Operations
1. Finds all matches where the team is either home or away team
2. Deletes all those matches from the database
3. Deletes the team record itself (in `delete_team_and_matches`)
4. Commits the transaction
5. Logs the action in the audit log

### Audit Logging
All deletions are automatically logged with:
- Action type: DELETE_TEAM_AND_MATCHES or REMOVE_TEAM_FROM_TOURNAMENT
- Team name
- Number of matches deleted
- Tournament ID (if applicable)

### Error Handling
- Rolls back database transactions on errors
- Returns descriptive error messages
- Handles cases where team doesn't exist

## Security Considerations
- These endpoints should be protected and only accessible to administrators
- Consider adding authentication checks before deploying to production
- Validate team IDs to prevent injection attacks

## Testing
The functionality has been tested with:
- Deleting teams with no matches
- Deleting teams with multiple matches
- Removing teams from specific tournaments
- Error cases (non-existent team IDs)