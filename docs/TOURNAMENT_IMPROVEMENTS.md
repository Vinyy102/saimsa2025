# SAIMSA 2025 Tournament Improvements

This document summarizes the improvements made to the tournament management system to address the following requirements:

1. Remove cancelled tournaments from the toggle list
2. Prevent creating multiple tournaments for the same sport unless the existing tournament is deleted or completed

## Changes Made

### 1. Filter Cancelled Tournaments from Display

**File:** `app/services/tournament_service.py`
**Method:** `get_tournaments_with_matches()`

Modified the method to exclude tournaments with status 'cancelled' when retrieving tournaments for display. This ensures that cancelled tournaments do not appear in the toggle lists on the matches and standings pages.

```python
# Get all tournaments that are not cancelled
tournaments = Tournament.query.filter(
    Tournament.status != 'cancelled'
).all()
```

### 2. Prevent Multiple Tournaments for Same Sport

**File:** `app/services/tournament_service.py`
**Method:** `generate_tournament_for_sport()`

Added a check to prevent creating a new tournament for a sport if an active tournament already exists:

```python
# Check for existing tournament for this sport that is not finished or deleted
existing_tournament = Tournament.query.filter(
    Tournament.sport_id == sport_id,
    Tournament.is_finished == False,
    Tournament.is_deleted == False,
    Tournament.status != 'cancelled',
    Tournament.status != 'completed'
).first()
if existing_tournament:
    return {
        'success': False,
        'error': f'A tournament already exists for {sport.name}. Please finish or delete the existing tournament before creating a new one.'
    }
```

**File:** `app/services/tournament_service.py`
**Method:** `generate_tournaments_for_sports()`

Applied the same logic when generating multiple tournaments by sport:

```python
# Check if a tournament already exists for this sport that is not finished or deleted
existing_tournament = Tournament.query.filter(
    Tournament.sport_id == sport_id,
    Tournament.is_finished == False,
    Tournament.is_deleted == False,
    Tournament.status != 'cancelled',
    Tournament.status != 'completed'
).first()

if existing_tournament:
    # Skip creating tournament for this sport
    continue
```

### 3. Updated User Interface Messages

**File:** `app/templates/tournament/tournament.html`

Updated the note to inform users that only one active tournament per sport is allowed:

```html
<strong>Note:</strong> Only one active tournament per sport is allowed. 
You must finish or delete an existing tournament before creating a new one for the same sport.
```

**File:** `app/templates/test/test.html`

Applied the same note to the test tournament page.

### 4. Enhanced User Feedback

**File:** `app/routes.py`

Improved error messages when tournament creation is prevented due to existing active tournaments:

- In `generate_test_tournament()` route: Added specific feedback about existing tournaments
- In `generate_tournaments_by_sport()` route: Added specific feedback about existing tournaments

## How It Works

### Tournament Status Management

Tournaments can have the following statuses:
- **planning**: Initial state
- **registration_open**: Registration period
- **ongoing**: Tournament in progress
- **completed**: Tournament finished successfully
- **cancelled**: Tournament cancelled

Additionally, tournaments have:
- **is_finished**: Boolean flag indicating if tournament is finished
- **is_deleted**: Boolean flag indicating if tournament is deleted

### Active Tournament Definition

An "active" tournament is one that:
- Is NOT marked as finished (`is_finished = False`)
- Is NOT marked as deleted (`is_deleted = False`)
- Does NOT have status 'cancelled'
- Does NOT have status 'completed'

### Tournament Creation Logic

When attempting to create a new tournament:
1. The system checks if an active tournament already exists for the same sport
2. If an active tournament exists, creation is prevented with a clear error message
3. If no active tournament exists, the new tournament is created

### Tournament Completion/Deletion

To allow creation of a new tournament for a sport:
1. **Finish** the existing tournament (marks `is_finished = True` and `status = 'completed'`)
2. **Delete** the existing tournament (marks `is_deleted = True`)
3. **Cancel** the existing tournament (sets `status = 'cancelled'`)

## Benefits

1. **Cleaner UI**: Cancelled tournaments no longer clutter the toggle lists
2. **Data Integrity**: Prevents confusion from multiple active tournaments for the same sport
3. **Better User Experience**: Clear error messages guide users on how to manage tournaments
4. **Consistent State**: Ensures tournament lifecycle is properly managed

## Testing

The implementation has been tested to ensure:
- Cancelled tournaments are not displayed in toggle lists
- New tournaments cannot be created for sports with active tournaments
- Finished/deleted/cancelled tournaments do not block new tournament creation
- Appropriate error messages are displayed to users