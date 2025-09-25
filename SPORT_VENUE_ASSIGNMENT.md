# Sports-Venue Assignment Implementation

This document describes how the sports-venues relationship is used to assign venues to matches in the SAIMSA 2025 system.

## Overview

The system uses a many-to-many relationship between sports and venues to ensure that matches are assigned to appropriate venues based on the sport being played.

## Database Relationship

The relationship is implemented through an association table:

```python
# Association table for venue-sports many-to-many relationship
venue_sports = db.Table('venue_sports',
    db.Column('venue_id', db.Integer, db.ForeignKey('venues.id'), primary_key=True),
    db.Column('sport_id', db.Integer, db.ForeignKey('sports.id'), primary_key=True)
)

# In Venue model
sports = db.relationship('Sport', secondary='venue_sports', back_populates='venues')

# In Sport model
venues = db.relationship('Venue', secondary='venue_sports', back_populates='sports')
```

## Implementation Details

### 1. Getting Sport-Specific Venues

The [MatchService.get_sport_specific_venues()](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\services\match_service.py#L14-L32) method retrieves all active venues associated with a specific sport:

```python
@staticmethod
def get_sport_specific_venues(sport_id: int) -> List[Venue]:
    return Venue.query.join(Venue.sports).filter(
        Venue.is_active == True,
        Sport.id == sport_id
    ).all()
```

### 2. Assigning Venues to Individual Matches

The [MatchService.assign_venue_to_match()](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\services\match_service.py#L34-L63) method assigns a venue to a single match:

```python
@staticmethod
def assign_venue_to_match(match: Match) -> bool:
    # Get sport ID from match teams
    sport_id = None
    if match.home_team and match.home_team.sport_id:
        sport_id = match.home_team.sport_id
    elif match.away_team and match.away_team.sport_id:
        sport_id = match.away_team.sport_id
    
    if not sport_id:
        return False
    
    # Get sport-specific venues
    venues = MatchService.get_sport_specific_venues(sport_id)
    
    # Fallback to all active venues if none found
    if not venues:
        venues = Venue.query.filter_by(is_active=True).all()
        if not venues:
            return False
    
    # Assign random venue from available options
    selected_venue = random.choice(venues)
    match.venue_id = selected_venue.id
    match.location = selected_venue.name
    
    return True
```

### 3. Bulk Venue Assignment

The [MatchService.assign_venues_to_matches()](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\services\match_service.py#L65-L85) method handles bulk assignment:

```python
@staticmethod
def assign_venues_to_matches(matches: List[Match]) -> int:
    assigned_count = 0
    
    for match in matches:
        if match.venue_id is None and match.status == 'scheduled':
            if MatchService.assign_venue_to_match(match):
                assigned_count += 1
    
    # Commit changes
    if assigned_count > 0:
        db.session.commit()
    
    return assigned_count
```

## Usage in Routes

The venue assignment functionality is exposed through the `/assign_venues_to_matches` route:

```python
@main.route('/assign_venues_to_matches', methods=['POST'])
@login_required
@sport_database_required
def assign_venues_to_matches():
    # Get matches without venues
    matches_without_venues = Match.query.filter(
        Match.status == 'scheduled',
        Match.venue_id.is_(None)
    ).all()
    
    # Use MatchService for assignment
    from .services.match_service import MatchService
    assigned_count = MatchService.assign_venues_to_matches(matches_without_venues)
    
    # Handle results
    if assigned_count > 0:
        flash(f'Successfully assigned venues to {assigned_count} matches.', 'success')
    else:
        flash('No venues could be assigned to matches.', 'warning')
```

## Benefits of This Approach

1. **Sport-Specific Venue Assignment**: Matches are assigned to venues that are appropriate for the sport being played
2. **Fallback Mechanism**: If no sport-specific venues are available, the system falls back to all active venues
3. **Even Distribution**: The system can be extended to distribute matches evenly across available venues
4. **Flexibility**: Venues can be associated with multiple sports, and sports can use multiple venues

## Testing

To test the implementation, run:

```bash
python test_sport_venue_assignment.py
```

This script will:
1. Verify the sports-venues relationship is working
2. Test assigning venues to individual matches
3. Test bulk venue assignment functionality