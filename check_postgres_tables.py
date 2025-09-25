#!/usr/bin/env python3
"""
Script to check PostgreSQL database tables directly.
"""

import psycopg2
from psycopg2 import sql

def check_postgres_tables():
    """Check PostgreSQL tables directly"""
    print("Checking PostgreSQL database tables...")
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
        
        # Get all table names
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables]
        
        print(f"Tables in database: {table_names}")
        
        # Check structure of each table
        for table_name in table_names:
            print(f"\nTable: {table_name}")
            print("-" * 30)
            
            # Get column information
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = %s
                ORDER BY ordinal_position
            """, (table_name,))
            
            columns = cursor.fetchall()
            
            for column in columns:
                print(f"  {column[0]}: {column[1]} (nullable: {column[2]})")
        
        # Test inserting sample data with the new structure
        print("\nTesting data operations...")
        try:
            # Insert test data using the new structure
            cursor.execute("INSERT INTO sports (name) VALUES ('Test Sport')")
            
            # Get the sport ID we just inserted
            cursor.execute("SELECT id FROM sports WHERE name = 'Test Sport'")
            sport_result = cursor.fetchone()
            if sport_result:
                sport_id = sport_result[0]
                cursor.execute("INSERT INTO teams (municipality, country, sport_id) VALUES (%s, %s, %s)", 
                              ('Test Team', 'Test Country', sport_id))
                conn.commit()
                print("✓ Data insertion successful")
                
                # Query test data
                cursor.execute("SELECT * FROM sports WHERE name = 'Test Sport'")
                sports = cursor.fetchall()
                print(f"✓ Query successful: {len(sports)} sports found")
                
                cursor.execute("SELECT * FROM teams WHERE municipality = 'Test Team'")
                teams = cursor.fetchall()
                print(f"✓ Query successful: {len(teams)} teams found")
                
                # Clean up test data
                cursor.execute("DELETE FROM teams WHERE municipality = 'Test Team'")
                cursor.execute("DELETE FROM sports WHERE name = 'Test Sport'")
                conn.commit()
                print("✓ Test data cleaned up")
            else:
                print("✗ Could not retrieve sport ID for testing")
            
        except Exception as e:
            print(f"✗ Data operation failed: {e}")
        
        conn.close()
        print("\nPostgreSQL database check completed!")
        
    except Exception as e:
        print(f"Error connecting to PostgreSQL database: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    check_postgres_tables()