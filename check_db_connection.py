#!/usr/bin/env python3
"""
Script to check database connection and configuration.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.config import Config

def check_db_connection():
    """Check database connection and configuration"""
    print("Database Configuration Check")
    print("=" * 30)
    
    print(f"Database URI: {Config.SQLALCHEMY_DATABASE_URI}")
    
    # Check if DATABASE_URL environment variable is set
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        print(f"DATABASE_URL environment variable: {database_url}")
    else:
        print("DATABASE_URL environment variable: Not set (using default)")
    
    # Check if it's PostgreSQL or SQLite
    if Config.SQLALCHEMY_DATABASE_URI.startswith('postgresql://'):
        print("Database type: PostgreSQL")
        try:
            import psycopg2
            print("✓ psycopg2 driver available")
        except ImportError:
            print("✗ psycopg2 driver not available")
    else:
        print("Database type: SQLite")
        try:
            import sqlite3
            print("✓ sqlite3 driver available")
        except ImportError:
            print("✗ sqlite3 driver not available")

if __name__ == "__main__":
    check_db_connection()