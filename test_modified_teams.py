#!/usr/bin/env python3
"""
Script to test the modified teams table structure.
"""

import psycopg2

def test_modified_teams():
    """Test the modified teams table structure"""
    print("Testing modified teams table structure...")
    print("=" * 40)
    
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
        
        # Test inserting data with the new structure
        print("Testing data insertion with new structure...")
        
        # First, get a sport ID to use for testing
        cursor.execute("SELECT id FROM sports LIMIT 1")
        sport_result = cursor.fetchone()
        
        if sport_result:
            sport_id = sport_result[0]
            print(f"Using sport ID {sport_id} for testing")
            
            # Insert a test team with the new structure
            try:
                cursor.execute("""
                    INSERT INTO teams (municipality, country, sport_id) 
                    VALUES (%s, %s, %s)
                """, ("Test Municipality", "Test Country", sport_id))
                
                conn.commit()
                print("✓ Data insertion with new structure successful")
                
                # Query the inserted data
                cursor.execute("SELECT * FROM teams WHERE municipality = 'Test Municipality'")
                team = cursor.fetchone()
                
                if team:
                    print(f"✓ Data query successful:")
                    print(f"  ID: {team[0]}")
                    print(f"  Municipality: {team[1]}")
                    print(f"  Created At: {team[2]}")
                    print(f"  Country: {team[3]}")
                    print(f"  Sport ID: {team[4]}")
                else:
                    print("✗ Data query failed")
                
                # Clean up test data
                cursor.execute("DELETE FROM teams WHERE municipality = 'Test Municipality'")
                conn.commit()
                print("✓ Test data cleaned up")
                
            except Exception as e:
                print(f"✗ Data insertion failed: {e}")
        else:
            print("No sports found in database for testing")
        
        conn.close()
        print("\nTeams table testing completed!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    test_modified_teams()