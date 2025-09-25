# SAIMSA 2025 - Tournament Management System

This document describes the new tournament management system that links sports with tournaments and other essential entities for generating tournaments.

## Overview

The tournament management system provides a comprehensive framework for organizing and managing sports tournaments. It links sports with tournaments and connects various entities needed for tournament generation.

## Database Schema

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

### Matches Table (Updated)
The matches table has been updated with a new column:
- **tournament_id**: Foreign key to the tournaments table (links match to a specific tournament)

## Relationships

1. **Sports** ↔ **Tournaments**: One-to-Many (One sport can have many tournaments)
2. **Tournaments** ↔ **Teams**: Many-to-Many (A tournament can include many teams, and a team can participate in many tournaments)
3. **Tournaments** ↔ **Matches**: One-to-Many (One tournament can have many matches)
4. **Tournaments** ↔ **Admins**: Many-to-One (Many tournaments can be created by one admin)
5. **Sports** ↔ **Teams**: One-to-Many (One sport can have many teams)
6. **Teams** ↔ **Players**: One-to-Many (One team can have many players)
7. **Teams** ↔ **Matches**: One-to-Many (One team can play in many matches, both as home and away)
8. **Venues** ↔ **Matches**: One-to-Many (One venue can host many matches)
9. **Admins** ↔ **Admins**: Self-referencing (One admin can create many other admins)
10. **Admins** ↔ **Venues**: One-to-Many (One admin can create many venues)

## Tournament Lifecycle

1. **Planning**: Tournament is created with basic details
2. **Registration Open**: Teams can register for the tournament
3. **Ongoing**: Tournament is in progress with matches being played
4. **Completed**: Tournament has finished
5. **Cancelled**: Tournament was cancelled

## Tournament Features

### Group Stage
- Configurable number of groups
- Automatic group assignment for teams
- Group standings calculation
- Progression to knockout stage

### Knockout Stage
- Single or double elimination brackets
- Automatic bracket generation
- Third place match option
- Final match

## Usage Examples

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

### Finding all tournaments for a sport:
```python
sport = Sport.query.filter_by(code='netball').first()
tournaments = Tournament.query.filter_by(sport_id=sport.id).all()
```

### Getting all teams in a tournament:
```python
tournament = Tournament.query.first()
teams = tournament.teams
```

## Benefits

1. **Flexible Tournament Structure**: Support for both group stages and knockout stages
2. **Sport Integration**: Each tournament is linked to a specific sport
3. **Team Management**: Many-to-many relationship allows teams to participate in multiple tournaments
4. **Admin Tracking**: Each tournament is linked to its creator
5. **Match Organization**: All matches are linked to their respective tournaments
6. **Status Tracking**: Comprehensive status management for tournament lifecycle
7. **Scalability**: Configurable parameters for different tournament sizes and formats

The tournament management system provides a robust foundation for organizing and managing sports tournaments while maintaining proper relationships with all essential entities.