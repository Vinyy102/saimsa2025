#!/usr/bin/env python3
"""
Script to verify the simplified database structure.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db

def verify_simplified_db():
    """Verify the simplified database structure"""
    app = create_app()
    
    with app.app_context():
        print("Verifying simplified database structure...")
        print("=" * 50)
        
        # Get table names
        table_names = db.engine.table_names()
        print(f"Tables in database: {table_names}")
        
        # For each table, show its structure
        for table_name in table_names:
            print(f"\nTable: {table_name}")
            print("-" * 30)
            
            # Get column information
            result = db.session.execute(db.text(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table_name}'"))
            columns = result.fetchall()
            
            for column in columns:
                print(f"  {column[0]}: {column[1]}")

if __name__ == "__main__":
    verify_simplified_db()