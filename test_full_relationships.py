#!/usr/bin/env python3
"""
Script to test the full relationships between sports, tournaments, teams, and tournament_teams.
"""

import psycopg2

def test_full_relationships():
    """Test the full relationships between all tables"""
    print("Testing full relationships between sports, tournaments, teams, and tournament_teams...")
    print("=" * 90)
    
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
        
        # Test the complete relationship chain: Sport -> Tournament -> Teams
        print("Testing complete relationship chain...")
        
        # First, get a sport to use for testing
        cursor.execute("SELECT id, name FROM sports ORDER BY id LIMIT 1")
        sport_result = cursor.fetchone()
        
        if sport_result:
            sport_id, sport_name = sport_result
            print(f"Using sport: {sport_name} (ID: {sport_id})")
            
            # Create a test tournament with the sport
            cursor.execute("INSERT INTO tournaments (name, sport_id) VALUES (%s, %s)", 
                          ("Championship 2025", sport_id))
            cursor.execute("SELECT id FROM tournaments WHERE name = 'Championship 2025'")
            tournament_result = cursor.fetchone()
            tournament_id = tournament_result[0] if tournament_result else None
            
            if tournament_id:
                print(f"Created tournament: Championship 2025 (ID: {tournament_id})")
                
                # Create multiple test teams
                teams_data = [
                    ("Municipality A", "Country A"),
                    ("Municipality B", "Country B"),
                    ("Municipality C", "Country C")
                ]
                
                team_ids = []
                for municipality, country in teams_data:
                    cursor.execute("""
                        INSERT INTO teams (municipality, country, sport_id) 
                        VALUES (%s, %s, %s)
                    """, (municipality, country, sport_id))
                    
                    cursor.execute("SELECT id FROM teams WHERE municipality = %s", (municipality,))
                    team_result = cursor.fetchone()
                    if team_result:
                        team_ids.append(team_result[0])
                        print(f"Created team: {municipality} (ID: {team_result[0]})")
                
                # Link all teams to the tournament
                for team_id in team_ids:
                    cursor.execute("""
                        INSERT INTO tournament_teams (tournament_id, team_id) 
                        VALUES (%s, %s)
                    """, (tournament_id, team_id))
                
                conn.commit()
                print(f"✓ Linked {len(team_ids)} teams to tournament")
                
                # Test various relationship queries
                print("\nTesting relationship queries...")
                
                # Query 1: Get all tournaments for a specific sport
                cursor.execute("""
                    SELECT t.id, t.name 
                    FROM tournaments t 
                    WHERE t.sport_id = %s
                """, (sport_id,))
                tournaments = cursor.fetchall()
                print(f"✓ Found {len(tournaments)} tournament(s) for sport '{sport_name}'")
                for t in tournaments:
                    print(f"    - {t[1]} (ID: {t[0]})")
                
                # Query 2: Get all teams for a specific tournament
                cursor.execute("""
                    SELECT tm.id, tm.municipality, tm.country
                    FROM teams tm 
                    JOIN tournament_teams tt ON tm.id = tt.team_id 
                    WHERE tt.tournament_id = %s
                """, (tournament_id,))
                teams = cursor.fetchall()
                print(f"✓ Found {len(teams)} team(s) for tournament 'Championship 2025'")
                for t in teams:
                    print(f"    - {t[1]}, {t[2]} (ID: {t[0]})")
                
                # Query 3: Get the sport for a specific tournament
                cursor.execute("""
                    SELECT s.id, s.name 
                    FROM sports s 
                    JOIN tournaments t ON s.id = t.sport_id 
                    WHERE t.id = %s
                """, (tournament_id,))
                sport_info = cursor.fetchone()
                if sport_info:
                    print(f"✓ Tournament 'Championship 2025' belongs to sport: {sport_info[1]}")
                
                # Query 4: Get all tournaments for a specific team
                if team_ids:
                    first_team_id = team_ids[0]
                    cursor.execute("""
                        SELECT t.id, t.name
                        FROM tournaments t
                        JOIN tournament_teams tt ON t.id = tt.tournament_id
                        WHERE tt.team_id = %s
                    """, (first_team_id,))
                    team_tournaments = cursor.fetchall()
                    cursor.execute("SELECT municipality FROM teams WHERE id = %s", (first_team_id,))
                    team_name = cursor.fetchone()
                    if team_name:
                        print(f"✓ Team '{team_name[0]}' is participating in {len(team_tournaments)} tournament(s)")
                
                # Clean up test data
                for team_id in team_ids:
                    cursor.execute("DELETE FROM tournament_teams WHERE team_id = %s", (team_id,))
                
                for team_id in team_ids:
                    cursor.execute("DELETE FROM teams WHERE id = %s", (team_id,))
                
                cursor.execute("DELETE FROM tournaments WHERE id = %s", (tournament_id,))
                conn.commit()
                print("✓ Test data cleaned up")
                
            else:
                print("✗ Failed to create test tournament")
        else:
            print("No sports found in database for testing")
        
        conn.close()
        print("\nFull relationship testing completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    test_full_relationships()