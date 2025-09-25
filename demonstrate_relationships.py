#!/usr/bin/env python3
"""
Script to demonstrate practical queries for the relationships between sports, tournaments, teams, and tournament_teams.
"""

import psycopg2

def demonstrate_relationships():
    """Demonstrate practical queries for the relationships"""
    print("Demonstrating practical queries for the relationships...")
    print("=" * 60)
    
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="saimsa_db",
            user="saimsa_user",
            password="saimsa_pass"
        )
        
        cursor = conn.cursor()
        
        print("Example queries that demonstrate the relationships:")
        print()
        
        # Example 1: Get all tournaments for a specific sport
        print("1. Get all tournaments for Soccer:")
        cursor.execute("""
            SELECT t.id, t.name, t.created_at
            FROM tournaments t
            JOIN sports s ON t.sport_id = s.id
            WHERE s.name = 'SOCCER'
        """)
        tournaments = cursor.fetchall()
        if tournaments:
            for t in tournaments:
                print(f"   - {t[1]} (ID: {t[0]}, Created: {t[2]})")
        else:
            print("   No tournaments found for Soccer")
        print()
        
        # Example 2: Get all teams for a specific tournament
        print("2. Get all teams for a specific tournament (using tournament ID 1 as example):")
        cursor.execute("""
            SELECT tm.id, tm.municipality, tm.country, tm.created_at
            FROM teams tm
            JOIN tournament_teams tt ON tm.id = tt.team_id
            WHERE tt.tournament_id = 1
        """)
        teams = cursor.fetchall()
        if teams:
            for t in teams:
                print(f"   - {t[1]}, {t[2]} (ID: {t[0]}, Created: {t[3]})")
        else:
            print("   No teams found for tournament ID 1")
        print()
        
        # Example 3: Get the sport for a specific team
        print("3. Get the sport for a specific team (using team ID 1 as example):")
        cursor.execute("""
            SELECT s.name, s.id
            FROM sports s
            JOIN teams t ON s.id = t.sport_id
            WHERE t.id = 1
        """)
        sport = cursor.fetchone()
        if sport:
            print(f"   - Team ID 1 belongs to sport: {sport[0]} (ID: {sport[1]})")
        else:
            print("   - No sport found for team ID 1")
        print()
        
        # Example 4: Get all tournaments and their associated sports
        print("4. Get all tournaments with their associated sports:")
        cursor.execute("""
            SELECT t.name AS tournament_name, s.name AS sport_name
            FROM tournaments t
            JOIN sports s ON t.sport_id = s.id
            ORDER BY s.name, t.name
        """)
        tournament_sports = cursor.fetchall()
        if tournament_sports:
            for ts in tournament_sports:
                print(f"   - {ts[0]} ({ts[1]})")
        else:
            print("   No tournaments found")
        print()
        
        # Example 5: Get all teams for a specific sport
        print("5. Get all teams for Soccer:")
        cursor.execute("""
            SELECT tm.id, tm.municipality, tm.country
            FROM teams tm
            JOIN sports s ON tm.sport_id = s.id
            WHERE s.name = 'SOCCER'
        """)
        soccer_teams = cursor.fetchall()
        if soccer_teams:
            for st in soccer_teams:
                print(f"   - {st[1]}, {st[2]} (ID: {st[0]})")
        else:
            print("   No teams found for Soccer")
        print()
        
        # Example 6: Complex query - Get tournaments with team counts
        print("6. Get tournaments with team counts:")
        cursor.execute("""
            SELECT t.name AS tournament_name, s.name AS sport_name, COUNT(tt.team_id) AS team_count
            FROM tournaments t
            JOIN sports s ON t.sport_id = s.id
            LEFT JOIN tournament_teams tt ON t.id = tt.tournament_id
            GROUP BY t.id, t.name, s.name
            ORDER BY s.name, t.name
        """)
        tournament_counts = cursor.fetchall()
        if tournament_counts:
            for tc in tournament_counts:
                print(f"   - {tc[0]} ({tc[1]}): {tc[2]} teams")
        else:
            print("   No tournaments found")
        
        conn.close()
        print("\nDemonstration completed!")
        
        print("\nSummary of relationships:")
        print("- Sports table is linked to Tournaments table via sport_id")
        print("- Teams table is linked to Tournaments table via tournament_teams junction table")
        print("- Teams table also has a direct link to Sports table via sport_id")
        print("- All relationships are enforced by foreign key constraints")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    demonstrate_relationships()