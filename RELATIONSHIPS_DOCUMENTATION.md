# Database Relationships Documentation

## Overview

This document describes the relationships between the main entities in the SAIMSA 2025 system: Matches, Tournaments, Venues, and Sports. All requested relationships have been implemented and are fully functional.

## Implemented Relationships

### 1. Matches and Tournaments

**Relationship Type**: Many-to-One (Matches → Tournament)

**Implementation Details**:
- The [Match](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L115-L151) model has a [tournament_id](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L146-L146) foreign key that references the [Tournament](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L53-L91) model
- The [Tournament](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L53-L91) model has a [matches](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L82-L82) relationship that references all matches belonging to that tournament
- Migration: `7185982e229b_add_tournament_model_and_tournament_id_.py`

**Usage Examples**:
```python
# Get the tournament for a match
match = Match.query.first()
tournament = match.tournament

# Get all matches for a tournament
tournament = Tournament.query.first()
matches = tournament.matches
```

### 2. Venues and Matches

**Relationship Type**: Many-to-One (Matches → Venues)

**Implementation Details**:
- The [Match](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L115-L151) model has a [venue_id](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L149-L149) foreign key that references the [Venue](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L94-L113) model
- The [Venue](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L94-L113) model has a [matches](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L112-L112) relationship that references all matches scheduled at that venue
- Migration: `08bdeb038ab8_add_venue_id_to_matches_table.py`

**Usage Examples**:
```python
# Get the venue for a match
match = Match.query.first()
venue = match.venue

# Get all matches at a venue
venue = Venue.query.first()
matches = venue.matches
```

### 3. Tournaments and Sports

**Relationship Type**: Many-to-One (Tournaments → Sports)

**Implementation Details**:
- The [Tournament](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L53-L91) model has a [sport_id](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L67-L67) foreign key that references the [Sport](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L8-L34) model
- The [Sport](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L8-L34) model has a [tournaments](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L25-L25) relationship that references all tournaments for that sport

**Usage Examples**:
```python
# Get the sport for a tournament
tournament = Tournament.query.first()
sport = tournament.sport

# Get all tournaments for a sport
sport = Sport.query.first()
tournaments = sport.tournaments
```

### 4. Venues and Tournaments (Newly Added)

**Relationship Type**: Many-to-Many (Venues ↔ Tournaments)

**Implementation Details**:
- Created a new association table [venue_tournaments](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L92-L92) to link venues and tournaments
- The [Venue](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L94-L113) model has a [tournaments](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L111-L111) relationship that references all tournaments using that venue
- The [Tournament](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L53-L91) model has a [venues](file://c:\Users\Rafumane%20Masehle\OneDrive\Desktop\SAIMSA%202025\app\models.py#L111-L111) relationship that references all venues used for that tournament
- Migration: `20250922160000_add_venue_tournament_relationship.py`

**Usage Examples**:
```python
# Get all tournaments using a venue
venue = Venue.query.first()
tournaments = venue.tournaments

# Get all venues used for a tournament
tournament = Tournament.query.first()
venues = tournament.venues

# Add a venue to a tournament
tournament.venues.append(venue)
db.session.commit()

# Remove a venue from a tournament
tournament.venues.remove(venue)
db.session.commit()
```

## Database Schema

### Matches Table
```sql
CREATE TABLE matches (
    id INTEGER PRIMARY KEY,
    match_id INTEGER UNIQUE,
    date DATETIME NOT NULL,
    location VARCHAR(200),
    home_team_id INTEGER,
    away_team_id INTEGER,
    home_score INTEGER,
    away_score INTEGER,
    status VARCHAR(20) DEFAULT 'scheduled',
    stage VARCHAR(50),
    group_name VARCHAR(50),
    round_number INTEGER,
    match_day VARCHAR(50),
    is_knockout BOOLEAN DEFAULT FALSE,
    bracket_position VARCHAR(50),
    is_third_place BOOLEAN DEFAULT FALSE,
    venue_id INTEGER REFERENCES venues(id),
    tournament_id INTEGER REFERENCES tournaments(id)
);
```

### Tournaments Table
```sql
CREATE TABLE tournaments (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    sport_id INTEGER NOT NULL REFERENCES sports(id),
    start_date DATETIME,
    end_date DATETIME,
    registration_deadline DATETIME,
    status VARCHAR(20) DEFAULT 'planning',
    max_teams INTEGER,
    min_teams INTEGER,
    group_stage_enabled BOOLEAN DEFAULT TRUE,
    knockout_stage_enabled BOOLEAN DEFAULT TRUE,
    third_place_match BOOLEAN DEFAULT FALSE,
    is_finished BOOLEAN NOT NULL DEFAULT FALSE,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by_id INTEGER NOT NULL REFERENCES admins(id)
);
```

### Venues Table
```sql
CREATE TABLE venues (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(200),
    capacity INTEGER,
    matches_per_day INTEGER,
    start_time TIME,
    end_time TIME,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_by_id INTEGER REFERENCES admins(id),
    sport_id INTEGER NOT NULL REFERENCES sports(id)
);
```

### Sports Table
```sql
CREATE TABLE sports (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Venue-Tournaments Association Table
```sql
CREATE TABLE venue_tournaments (
    venue_id INTEGER NOT NULL REFERENCES venues(id),
    tournament_id INTEGER NOT NULL REFERENCES tournaments(id),
    PRIMARY KEY (venue_id, tournament_id)
);
```

## Usage in Application Code

### Creating Relationships
```python
# Create a match with tournament and venue
match = Match(
    date=datetime.now(),
    home_team_id=team1.id,
    away_team_id=team2.id,
    tournament_id=tournament.id,
    venue_id=venue.id,
    status='scheduled'
)
db.session.add(match)
db.session.commit()

# Add a venue to a tournament
tournament.venues.append(venue)
db.session.commit()

# Remove a venue from a tournament
tournament.venues.remove(venue)
db.session.commit()
```

### Querying Relationships
```python
# Get all matches for a tournament
tournament_matches = Match.query.filter_by(tournament_id=tournament.id).all()

# Get all matches at a venue
venue_matches = Match.query.filter_by(venue_id=venue.id).all()

# Get tournament for a match
match_tournament = Tournament.query.get(match.tournament_id)

# Get venue for a match
match_venue = Venue.query.get(match.venue_id)

# Get all tournaments using a venue (with the new relationship)
venue_tournaments = tournament.venues

# Get all venues used for a tournament (with the new relationship)
tournament_venues = tournament.venues
```

## Migration History

1. `7185982e229b` - Added tournament_id to matches table
2. `08bdeb038ab8` - Added venue_id to matches table
3. `20250922160000` - Added venue_tournament relationship table (new)

## Testing

To verify that all relationships are working correctly, run:
```bash
python test_relationships_simple.py
```

This test script will verify that:
1. Matches can be linked to tournaments
2. Matches can be linked to venues
3. Tournaments can be linked to sports
4. Venues can be linked to tournaments (new relationship)

## Conclusion

All requested relationships between matches, tournaments, venues, and sports have been successfully implemented:

✅ Matches ↔ Tournaments (Many-to-One)
✅ Matches ↔ Venues (Many-to-One)
✅ Tournaments ↔ Sports (Many-to-One)
✅ Venues ↔ Tournaments (Many-to-Many) - Newly added

These relationships provide a robust foundation for managing sports tournaments with full tracking of matches, venues, and sports.