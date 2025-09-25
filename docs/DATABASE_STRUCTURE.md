# SAIMSA 2025 - Unified Database Structure

This document describes the new unified database structure for SAIMSA 2025 that is optimized for PostgreSQL migration.

## Overview

The new database structure consolidates all data into a single database with proper relational integrity. This replaces the previous multi-database approach with bind keys.

## Database Schema

### Sports Table
- **id**: Primary key
- **name**: Name of the sport (e.g., "Netball", "Soccer")
- **code**: Unique code for the sport (e.g., "netball", "soccer")
- **description**: Description of the sport
- **created_at**: Timestamp when the sport was added

### Teams Table
- **id**: Primary key
- **name**: Name of the team
- **coach**: Name of the team coach
- **sport_id**: Foreign key to the sports table
- **created_at**: Timestamp when the team was added

### Players Table
- **id**: Primary key
- **name**: Name of the player
- **position**: Player's position
- **number**: Player's jersey number
- **team_id**: Foreign key to the teams table

### Tournaments Table
- **id**: Primary key
- **name**: Name of the tournament
- **description**: Detailed description of the tournament
- **sport_id**: Foreign key to the sports table (links tournament to a specific sport)
- **start_date**: Start date of the tournament
- **end_date**: End date of the tournament
- **registration_deadline**: Deadline for team registration
- **status**: Current status of the tournament (planning, registration_open, ongoing, completed, cancelled)
- **max_teams**: Maximum number of teams allowed in the tournament
- **min_teams**: Minimum number of teams required for the tournament
- **group_stage_enabled**: Boolean indicating if group stage is enabled
- **knockout_stage_enabled**: Boolean indicating if knockout stage is enabled
- **third_place_match**: Boolean indicating if third place match is included
- **created_at**: Timestamp when the tournament was created
- **created_by_id**: Foreign key to the admins table (creator of the tournament)

### Tournament-Teams Association Table
This is a many-to-many relationship table that links tournaments with teams:
- **tournament_id**: Foreign key to the tournaments table
- **team_id**: Foreign key to the teams table

### Matches Table
- **id**: Primary key
- **date**: Date and time of the match
- **location**: Location of the match
- **home_team_id**: Foreign key to the teams table (home team)
- **away_team_id**: Foreign key to the teams table (away team)
- **home_score**: Score of the home team
- **away_score**: Score of the away team
- **status**: Status of the match (scheduled, in_progress, completed)
- **stage**: Stage of the tournament (group, knockout, quarterfinal, semifinal, final)
- **group_name**: Name of the group (if applicable)
- **round_number**: Round number (if applicable)
- **match_day**: Match day identifier
- **is_knockout**: Boolean indicating if this is a knockout match
- **bracket_position**: Position in the bracket tree
- **is_third_place**: Boolean indicating if this is a third place match
- **venue_id**: Foreign key to the venues table
- **tournament_id**: Foreign key to the tournaments table (links match to a specific tournament)

### Admins Table
- **id**: Primary key
- **username**: Username for login
- **email**: Email address
- **password_hash**: Hashed password
- **admin_type**: Type of admin (head, managing, sporting)
- **sport_id**: Foreign key to the sports table (for managing/sporting admins)
- **created_at**: Timestamp when the admin was created
- **created_by_id**: Foreign key to the admins table (who created this admin)

### Venues Table
- **id**: Primary key
- **name**: Name of the venue
- **location**: Location of the venue
- **capacity**: Seating capacity
- **matches_per_day**: Number of matches that can be held per day
- **start_time**: Start time for matches
- **end_time**: End time for matches
- **is_active**: Boolean indicating if the venue is active
- **created_at**: Timestamp when the venue was added
- **created_by_id**: Foreign key to the admins table
- **sport_id**: Foreign key to the sports table (each venue is associated with a specific sport)

## Relationships

- **Sports** ↔ **Teams**: One-to-Many (One sport can have many teams)
- **Sports** ↔ **Tournaments**: One-to-Many (One sport can have many tournaments)
- **Sports** ↔ **Venues**: One-to-Many (One sport can have many venues)
- **Sports** ↔ **Admins**: One-to-Many (One sport can have many admins)
- **Tournaments** ↔ **Teams**: Many-to-Many (A tournament can include many teams, and a team can participate in many tournaments)
- **Tournaments** ↔ **Matches**: One-to-Many (One tournament can have many matches)
- **Tournaments** ↔ **Admins**: Many-to-One (Many tournaments can be created by one admin)
- **Teams** ↔ **Players**: One-to-Many (One team can have many players)
- **Teams** ↔ **Matches**: One-to-Many (One team can play in many matches, both as home and away)
- **Venues** ↔ **Matches**: One-to-Many (One venue can host many matches)
- **Admins** ↔ **Admins**: Self-referencing (One admin can create many other admins)
- **Admins** ↔ **Venues**: One-to-Many (One admin can create many venues)

## Admin Roles

1. **Head Admin** (`head`):
   - Full access to all features
   - Can manage all admins
   - Can manage all sports

2. **Managing Admin** (`managing`):
   - Can manage admins for their assigned sport
   - Can manage venues
   - Limited to their assigned sport

3. **Sporting Admin** (`sporting`):
   - Can update scores and match results
   - Can manage teams and players for their assigned sport
   - Limited to their assigned sport

## Login Process

The login process has been simplified to require only a username and password. The system automatically selects a default sport for the user's session based on the first available sport in the database.

## Migration to PostgreSQL

The new structure is designed to be easily migrated to PostgreSQL:

1. Update the `DATABASE_URL` in the configuration
2. The relationships and constraints are compatible with PostgreSQL
3. All data types used are supported in PostgreSQL

## Usage Examples

### Creating a new team for a sport:
```python
sport = Sport.query.filter_by(code='netball').first()
team = Team(name='Lightning Strikes', coach='Sarah Johnson', sport_id=sport.id)
db.session.add(team)
db.session.commit()
```

### Finding all teams for a sport:
```python
sport = Sport.query.filter_by(code='netball').first()
teams = Team.query.filter_by(sport_id=sport.id).all()
```

### Creating a new tournament:
```python
from datetime import datetime, timedelta

sport = Sport.query.filter_by(code='netball').first()
admin = Admin.query.first()

tournament = Tournament(
    name="Netball Championship 2025",
    description="Annual Netball Championship",
    sport_id=sport.id,
    start_date=datetime.now() + timedelta(days=30),
    end_date=datetime.now() + timedelta(days=45),
    registration_deadline=datetime.now() + timedelta(days=15),
    status='planning',
    max_teams=16,
    min_teams=4,
    group_stage_enabled=True,
    knockout_stage_enabled=True,
    third_place_match=True,
    created_by_id=admin.id
)
db.session.add(tournament)
db.session.commit()
```

### Adding teams to a tournament:
```python
# Get teams to add to tournament
teams = Team.query.filter_by(sport_id=sport.id).limit(8).all()

# Add teams to tournament
for team in teams:
    tournament.teams.append(team)
db.session.commit()
```

### Creating a new venue for a sport:
```python
from datetime import time

sport = Sport.query.filter_by(code='netball').first()
admin = Admin.query.first()  # Assuming there's at least one admin
venue = Venue(
    name='Netball Arena', 
    location='Sports Complex', 
    capacity=5000, 
    matches_per_day=10, 
    start_time=time(8, 0, 0),  # 08:00:00
    end_time=time(22, 0, 0),   # 22:00:00
    is_active=True, 
    created_by_id=admin.id,
    sport_id=sport.id
)
db.session.add(venue)
db.session.commit()
```

### Finding all venues for a sport:
```python
sport = Sport.query.filter_by(code='netball').first()
venues = Venue.query.filter_by(sport_id=sport.id).all()
```

### Checking admin permissions:
```python
admin = Admin.query.filter_by(username='admin').first()
if admin.is_head_admin():
    # Allow full access
    pass
elif admin.is_managing_admin():
    # Allow managing access for their sport
    pass
elif admin.is_sporting_admin():
    # Allow sporting access for their sport
    pass
```