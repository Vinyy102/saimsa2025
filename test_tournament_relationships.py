#!/usr/bin/env python3
"""
Script to test the relationships between sports, tournaments, and teams.
"""

import psycopg2

def test_tournament_relationships():
    """Test the relationships between sports, tournaments, and teams"""
    print("Testing relationships between sports, tournaments, and teams...")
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
        
        # Test the complete relationship chain: Sport -> Tournament -> Teams
        print("Testing complete relationship chain...")
        
        # First, get a sport ID to use for testing
        cursor.execute("SELECT id, name FROM sports LIMIT 1")
        sport_result = cursor.fetchone()
        
        if sport_result:
            sport_id, sport_name = sport_result
            print(f"Using sport: {sport_name} (ID: {sport_id})")
            
            # Insert a test tournament with the sport_id
            try:
                cursor.execute("""
                    INSERT INTO tournaments (name, sport_id) 
                    VALUES (%s, %s)
                """, ("Test Tournament", sport_id))
                
                # Get the tournament ID we just inserted
                cursor.execute("SELECT id FROM tournaments WHERE name = 'Test Tournament'")
                tournament_result = cursor.fetchone()
                
                if tournament_result:
                    tournament_id = tournament_result[0]
                    print(f"Created tournament: Test Tournament (ID: {tournament_id})")
                    
                    # Insert a test team
                    cursor.execute("""
                        INSERT INTO teams (municipality, country, sport_id) 
                        VALUES (%s, %s, %s)
                    """, ("Test Municipality", "Test Country", sport_id))
                    
                    # Get the team ID we just inserted
                    cursor.execute("SELECT id FROM teams WHERE municipality = 'Test Municipality'")
                    team_result = cursor.fetchone()
                    
                    if team_result:
                        team_id = team_result[0]
                        print(f"Created team: Test Municipality (ID: {team_id})")
                        
                        # Link the team to the tournament using the tournament_teams table
                        cursor.execute("""
                            INSERT INTO tournament_teams (tournament_id, team_id) 
                            VALUES (%s, %s)
                        """, (tournament_id, team_id))
                        
                        conn.commit()
                        print("✓ Linked team to tournament successfully")
                        
                        # Test querying the relationship
                        print("\nTesting relationship queries...")
                        
                        # Query 1: Get all tournaments for a sport
                        cursor.execute("""
                            SELECT t.id, t.name 
                            FROM tournaments t 
                            WHERE t.sport_id = %s
                        """, (sport_id,))
                        tournaments = cursor.fetchall()
                        print(f"✓ Found {len(tournaments)} tournament(s) for sport ID {sport_id}")
                        
                        # Query 2: Get all teams for a tournament
                        cursor.execute("""
                            SELECT tm.id, tm.municipality 
                            FROM teams tm 
                            JOIN tournament_teams tt ON tm.id = tt.team_id 
                            WHERE tt.tournament_id = %s
                        """, (tournament_id,))
                        teams = cursor.fetchall()
                        print(f"✓ Found {len(teams)} team(s) for tournament ID {tournament_id}")
                        
                        # Query 3: Get the sport for a tournament
                        cursor.execute("""
                            SELECT s.id, s.name 
                            FROM sports s 
                            JOIN tournaments t ON s.id = t.sport_id 
                            WHERE t.id = %s
                        """, (tournament_id,))
                        sport_info = cursor.fetchone()
                        if sport_info:
                            print(f"✓ Tournament belongs to sport: {sport_info[1]} (ID: {sport_info[0]})")
                        
                        # Clean up test data
                        cursor.execute("DELETE FROM tournament_teams WHERE tournament_id = %s AND team_id = %s", 
                                      (tournament_id, team_id))
                        cursor.execute("DELETE FROM teams WHERE id = %s", (team_id,))
                        cursor.execute("DELETE FROM tournaments WHERE id = %s", (tournament_id,))
                        conn.commit()
                        print("✓ Test data cleaned up")
                        
                    else:
                        print("✗ Failed to create test team")
                else:
                    print("✗ Failed to create test tournament")
                    
            except Exception as e:
                print(f"✗ Relationship test failed: {e}")
                conn.rollback()
        else:
            print("No sports found in database for testing")
        
        conn.close()
        print("\nRelationship testing completed!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    test_tournament_relationships()