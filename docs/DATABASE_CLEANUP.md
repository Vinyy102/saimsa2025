# SAIMSA 2025 - Database Cleanup

This document summarizes the cleanup of unnecessary databases in the instance directory as part of the transition to a single database architecture.

## Overview

As part of the migration from a multi-database bind system to a single unified database architecture, we have removed all legacy SQLite database files that were remnants of the previous architecture.

## Removed Databases

The following databases were removed as they were part of the old multi-database architecture:

1. **darts.db** - Old sport-specific database for darts
2. **main.db** - Old main database (authentication and shared data)
3. **netball40.db** - Old sport-specific database for netball 40+ (empty)
4. **netball_sport.db** - Old sport-specific database for netball
5. **snooker_doubles.db** - Old sport-specific database for snooker doubles
6. **snooker_singles.db** - Old sport-specific database for snooker singles
7. **soccer.db** - Old sport-specific database for soccer
8. **soccer40.db** - Old sport-specific database for soccer 40+ (empty)
9. **volleyball_female.db** - Old sport-specific database for women's volleyball
10. **volleyball_male.db** - Old sport-specific database for men's volleyball
11. **volleyball_mixed.db** - Old sport-specific database for mixed volleyball

## Current Database

### saimsa_unified.db
This is the current unified database that contains all data in a single SQLite file. It includes:
- Sports information
- Teams with sport associations
- Players
- Matches
- Venues with sport associations
- Admin users with role hierarchies
- All relationships properly defined

## Benefits of Cleanup

1. **Simplified Architecture**: Only one database file to manage
2. **Reduced Confusion**: No ambiguity about which database contains what data
3. **Easier Maintenance**: Single point of truth for all application data
4. **Cleaner Directory**: Instance folder now contains only the active database
5. **Prepared for PostgreSQL Migration**: The unified structure makes migration to PostgreSQL straightforward

## Next Steps

1. **PostgreSQL Migration**: The unified database structure is ready for migration to PostgreSQL
2. **Configuration Update**: Update configuration files to point to PostgreSQL instead of SQLite
3. **Data Migration**: Export data from saimsa_unified.db and import into PostgreSQL

The cleanup ensures a clean transition to the new single database architecture while maintaining all essential data and relationships.