#!/usr/bin/env python3
"""
Script to verify and establish foreign key constraints for tournament_teams table.
"""

import psycopg2

def verify_and_create_constraints():
    """Verify and create foreign key constraints for tournament_teams table"""
    print("Verifying and establishing foreign key constraints for tournament_teams table...")
    print("=" * 80)
    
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
        
        # Check if foreign key constraints already exist
        cursor.execute("""
            SELECT constraint_name 
            FROM information_schema.table_constraints 
            WHERE table_name = 'tournament_teams' 
            AND constraint_type = 'FOREIGN KEY'
        """)
        
        existing_constraints = [row[0] for row in cursor.fetchall()]
        print(f"Existing foreign key constraints: {existing_constraints}")
        
        # Check for tournament_id foreign key constraint
        tournament_fk_exists = any('tournament' in constraint.lower() for constraint in existing_constraints)
        if tournament_fk_exists:
            print("✓ Foreign key constraint for tournament_id already exists")
        else:
            print("Creating foreign key constraint for tournament_id...")
            try:
                cursor.execute("""
                    ALTER TABLE tournament_teams 
                    ADD CONSTRAINT fk_tournament_teams_tournament 
                    FOREIGN KEY (tournament_id) REFERENCES tournaments(id)
                """)
                print("✓ Created foreign key constraint for tournament_id")
            except Exception as e:
                print(f"✗ Failed to create foreign key constraint for tournament_id: {e}")
        
        # Check for team_id foreign key constraint
        team_fk_exists = any('team' in constraint.lower() for constraint in existing_constraints)
        if team_fk_exists:
            print("✓ Foreign key constraint for team_id already exists")
        else:
            print("Creating foreign key constraint for team_id...")
            try:
                cursor.execute("""
                    ALTER TABLE tournament_teams 
                    ADD CONSTRAINT fk_tournament_teams_team 
                    FOREIGN KEY (team_id) REFERENCES teams(id)
                """)
                print("✓ Created foreign key constraint for team_id")
            except Exception as e:
                print(f"✗ Failed to create foreign key constraint for team_id: {e}")
        
        # Commit the changes
        conn.commit()
        
        # Verify the constraints
        print("\nVerifying constraints...")
        cursor.execute("""
            SELECT tc.constraint_name, tc.constraint_type, kcu.column_name, ccu.table_name AS foreign_table_name, ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name
              AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = tc.constraint_name
              AND ccu.table_schema = tc.table_schema
            WHERE tc.table_name = 'tournament_teams'
        """)
        
        constraints = cursor.fetchall()
        if constraints:
            print("Foreign key constraints for tournament_teams table:")
            for constraint in constraints:
                print(f"  {constraint[0]}: {constraint[1]} on {constraint[2]} -> {constraint[3]}.{constraint[4]}")
        else:
            print("No foreign key constraints found for tournament_teams table")
        
        # Test the relationships with sample data
        print("\nTesting relationships with sample data...")
        try:
            # Get a sport ID
            cursor.execute("SELECT id FROM sports LIMIT 1")
            sport_result = cursor.fetchone()
            
            if sport_result:
                sport_id = sport_result[0]
                
                # Create a test tournament
                cursor.execute("INSERT INTO tournaments (name, sport_id) VALUES (%s, %s)", 
                              ("Test Tournament", sport_id))
                cursor.execute("SELECT id FROM tournaments WHERE name = 'Test Tournament'")
                tournament_result = cursor.fetchone()
                tournament_id = tournament_result[0] if tournament_result else None
                
                # Create a test team
                cursor.execute("INSERT INTO teams (municipality, country, sport_id) VALUES (%s, %s, %s)", 
                              ("Test Municipality", "Test Country", sport_id))
                cursor.execute("SELECT id FROM teams WHERE municipality = 'Test Municipality'")
                team_result = cursor.fetchone()
                team_id = team_result[0] if team_result else None
                
                if tournament_id and team_id:
                    # Link the team to the tournament
                    cursor.execute("INSERT INTO tournament_teams (tournament_id, team_id) VALUES (%s, %s)", 
                                  (tournament_id, team_id))
                    conn.commit()
                    print("✓ Successfully linked team to tournament")
                    
                    # Test querying the relationship
                    cursor.execute("""
                        SELECT t.name, tm.municipality 
                        FROM tournaments t
                        JOIN tournament_teams tt ON t.id = tt.tournament_id
                        JOIN teams tm ON tt.team_id = tm.id
                        WHERE t.id = %s
                    """, (tournament_id,))
                    
                    result = cursor.fetchone()
                    if result:
                        print(f"✓ Relationship query successful: {result[1]} is in {result[0]}")
                    else:
                        print("✗ Relationship query returned no results")
                    
                    # Clean up test data
                    cursor.execute("DELETE FROM tournament_teams WHERE tournament_id = %s AND team_id = %s", 
                                  (tournament_id, team_id))
                    cursor.execute("DELETE FROM teams WHERE id = %s", (team_id,))
                    cursor.execute("DELETE FROM tournaments WHERE id = %s", (tournament_id,))
                    conn.commit()
                    print("✓ Test data cleaned up")
                else:
                    print("✗ Failed to create test data")
            else:
                print("✗ No sports available for testing")
                
        except Exception as e:
            print(f"✗ Relationship test failed: {e}")
            conn.rollback()
        
        conn.close()
        print("\nForeign key constraint verification and establishment completed!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    verify_and_create_constraints()