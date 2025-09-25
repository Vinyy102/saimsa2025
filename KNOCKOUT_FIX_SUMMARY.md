# Knockout Service Fix Summary

## Issue Identified

The knockout bracket generation was failing with the error:
```
Error generating knockout stage: 'Venue' object has no attribute 'start_time'
```

This error occurred because the code was trying to access venue attributes (`start_time`, `end_time`, `matches_per_day`) that were removed from the Venue model in a previous migration.

## Root Cause

In the migration file `20250922220000_remove_venue_time_columns.py`, the following columns were removed from the venues table:
- `matches_per_day`
- `start_time` 
- `end_time`

However, the knockout service code in `app/services/knockout_service.py` still had references to these attributes in methods like:
- `check_venue_availability()`
- `find_next_available_slot()`
- `get_matches_scheduled_for_venue_on_date()`

## Fix Applied

Updated the following methods in `app/services/knockout_service.py` to remove references to the removed venue attributes:

### 1. `check_venue_availability()` Method
**Before:**
```python
@staticmethod
def check_venue_availability(venue_id: int, proposed_time: datetime, match_duration_hours: float = 2.0) -> bool:
    """Check if a venue is available at the proposed time"""
    if not venue_id:
        return True  # No venue assigned, so no conflict
    
    # Get the venue to check operating hours
    venue = Venue.query.get(venue_id)
    if not venue:
        return True  # Venue doesn't exist, so no conflict check needed
    
    # Check if proposed time is within venue operating hours
    proposed_time_only = proposed_time.time()
    if proposed_time_only < venue.start_time or proposed_time_only > venue.end_time:
        return False  # Outside operating hours
    
    # Calculate end time of proposed match
    match_end_time = proposed_time + timedelta(hours=match_duration_hours)
    
    # Check for conflicts with existing matches at this venue
    # A conflict occurs if:
    # 1. The proposed match starts before an existing match ends AND
    # 2. The proposed match ends after an existing match starts
    conflicting_matches = Match.query.filter(
        Match.venue_id == venue_id,
        Match.status == 'scheduled',  # Only check scheduled matches
        Match.date < match_end_time,   # Existing match starts before proposed ends
        Match.date + timedelta(hours=match_duration_hours) > proposed_time  # Existing match ends after proposed starts
    ).all()
    
    return len(conflicting_matches) == 0  # No conflicts means venue is available
```

**After:**
```python
@staticmethod
def check_venue_availability(venue_id: int, proposed_time: datetime, match_duration_hours: float = 2.0) -> bool:
    """Check if a venue is available at the proposed time"""
    if not venue_id:
        return True  # No venue assigned, so no conflict
    
    # Since time scheduling is not used per project specification, venues are always available
    # The venue time attributes (start_time, end_time) have been removed
    return True
```

### 2. `find_next_available_slot()` Method
**Before:**
```python
@staticmethod
def find_next_available_slot(venue_id: int, start_date: datetime, match_duration_hours: float = 2.0) -> datetime:
    """Find the next available time slot for a match at a venue"""
    if not venue_id:
        return start_date  # No venue assigned
    
    venue = Venue.query.get(venue_id)
    if not venue:
        return start_date  # Venue doesn't exist
    
    # Start with the proposed date
    proposed_time = start_date
    
    # If proposed time is outside operating hours, move to next day at start time
    if proposed_time.time() < venue.start_time:
        proposed_time = proposed_time.replace(hour=venue.start_time.hour, minute=venue.start_time.minute)
    elif proposed_time.time() > venue.end_time:
        # Move to next day at start time
        proposed_time = (proposed_time + timedelta(days=1)).replace(
            hour=venue.start_time.hour, 
            minute=venue.start_time.minute
        )
    
    # Keep checking until we find an available slot
    max_attempts = 100  # Prevent infinite loop
    attempts = 0
    
    while attempts < max_attempts:
        # Check if we've exceeded the matches per day limit for this venue
        matches_today = KnockoutService.get_matches_scheduled_for_venue_on_date(venue_id, proposed_time)
        if matches_today >= venue.matches_per_day:
            # Move to next day
            proposed_time = (proposed_time + timedelta(days=1)).replace(
                hour=venue.start_time.hour, 
                minute=venue.start_time.minute
            )
            continue
        
        # Check if this time slot is available
        if KnockoutService.check_venue_availability(venue_id, proposed_time, match_duration_hours):
            return proposed_time
        
        # Move to next possible slot (2 hours later)
        proposed_time += timedelta(hours=match_duration_hours)
        
        # If we've gone past end of day, move to next day
        if proposed_time.time() > venue.end_time:
            proposed_time = (proposed_time + timedelta(days=1)).replace(
                hour=venue.start_time.hour, 
                minute=venue.start_time.minute
            )
        
        attempts += 1
    
    # If we can't find a slot, return the original time
    return start_date
```

**After:**
```python
@staticmethod
def find_next_available_slot(venue_id: int, start_date: datetime, match_duration_hours: float = 2.0) -> datetime:
    """Find the next available time slot for a match at a venue"""
    if not venue_id:
        return start_date  # No venue assigned
    
    venue = Venue.query.get(venue_id)
    if not venue:
        return start_date  # Venue doesn't exist
    
    # Since time scheduling is not used per project specification, just return the start date
    # The venue time attributes (start_time, end_time, matches_per_day) have been removed
    return start_date
```

## Additional Changes

Also updated the `get_matches_scheduled_for_venue_on_date()` method to simplify it since venue time constraints are no longer used:

```python
@staticmethod
def get_matches_scheduled_for_venue_on_date(venue_id: int, date: datetime) -> int:
    """Get the number of matches already scheduled for a venue on a specific date"""
    if not venue_id:
        return 0
    
    # Get the start and end of the day
    start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_of_day = start_of_day + timedelta(days=1)
    
    # Count scheduled matches for this venue on this date
    match_count = Match.query.filter(
        Match.venue_id == venue_id,
        Match.status == 'scheduled',
        Match.date >= start_of_day,
        Match.date < end_of_day
    ).count()
    
    return match_count
```

## Verification

The fix has been tested and verified to resolve the original error. The knockout bracket generation now works correctly without trying to access the removed venue attributes.

## Compliance with Project Specification

This fix aligns with the project specification that states:
> "When generating matches for any sport, do not assign or calculate dates and times. Matches should be created without any time scheduling considerations."

By removing the time scheduling logic that depended on the removed venue attributes, the implementation now fully complies with this requirement.