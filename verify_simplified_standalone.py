#!/usr/bin/env python3
"""
Standalone script to verify the simplified database structure without using app models.
"""

import sys
import os
import psycopg2
from urllib.parse import urlparse

def get_database_connection():
    """Get database connection using DATABASE_URL environment variable or default SQLite"""
    database_url = os.environ.get('DATABASE_URL', 'sqlite:///site.db')
    
    if database_url.startswith('postgresql://'):
        # Parse PostgreSQL connection details
        parsed = urlparse(database_url)
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=parsed.port or 5432,
            database=parsed.path[1:],  # Remove leading '/'
            user=parsed.username,
            password=parsed.password
        )
        return conn
    else:
        # SQLite connection
        import sqlite3
        conn = sqlite3.connect('site.db')
        return conn

def verify_simplified_db():
    """Verify the simplified database structure"""
    print("Verifying simplified database structure...")
    print("=" * 50)
    
    try:
        conn = get_database_connection()
        cursor = conn.cursor()
        
        # Get table names
        if isinstance(conn, psycopg2.extensions.connection):
            # PostgreSQL
            cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
        else:
            # SQLite
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables]
        print(f"Tables in database: {table_names}")
        
        # For each table, show its structure
        for table_name in table_names:
            print(f"\nTable: {table_name}")
            print("-" * 30)
            
            # Get column information
            if isinstance(conn, psycopg2.extensions.connection):
                # PostgreSQL
                cursor.execute("""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = %s 
                    ORDER BY ordinal_position
                """, (table_name,))
            else:
                # SQLite
                cursor.execute(f"PRAGMA table_info({table_name})")
            
            columns = cursor.fetchall()
            
            for column in columns:
                if isinstance(conn, psycopg2.extensions.connection):
                    print(f"  {column[0]}: {column[1]}")
                else:
                    print(f"  {column[1]}: {column[2]}")
        
        # Test inserting and querying data
        print("\nTesting data operations...")
        
        # Insert test data
        try:
            if isinstance(conn, psycopg2.extensions.connection):
                # PostgreSQL
                cursor.execute("INSERT INTO sports (name) VALUES ('Test Sport')")
                cursor.execute("INSERT INTO teams (name) VALUES ('Test Team')")
            else:
                # SQLite
                cursor.execute("INSERT INTO sports (name) VALUES ('Test Sport')")
                cursor.execute("INSERT INTO teams (name) VALUES ('Test Team')")
            
            conn.commit()
            print("✓ Data insertion successful")
            
            # Query test data
            cursor.execute("SELECT * FROM sports")
            sports = cursor.fetchall()
            print(f"✓ Query successful: {len(sports)} sports found")
            
            cursor.execute("SELECT * FROM teams")
            teams = cursor.fetchall()
            print(f"✓ Query successful: {len(teams)} teams found")
            
            # Clean up test data
            if isinstance(conn, psycopg2.extensions.connection):
                cursor.execute("DELETE FROM sports WHERE name = 'Test Sport'")
                cursor.execute("DELETE FROM teams WHERE name = 'Test Team'")
            else:
                cursor.execute("DELETE FROM sports WHERE name = 'Test Sport'")
                cursor.execute("DELETE FROM teams WHERE name = 'Test Team'")
            
            conn.commit()
            print("✓ Test data cleaned up")
            
        except Exception as e:
            print(f"✗ Data operation failed: {e}")
        
        conn.close()
        print("\nDatabase verification completed successfully!")
        
    except Exception as e:
        print(f"Error connecting to database: {e}")

if __name__ == "__main__":
    verify_simplified_db()