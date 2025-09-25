#!/usr/bin/env python3
"""
Check the schema of the matches table
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up Flask app context
from app import create_app, db

def check_schema():
    app = create_app()
    
    with app.app_context():
        # Get table info
        inspector = db.inspect(db.engine)
        columns = inspector.get_columns('matches')
        
        print("Matches table schema:")
        for column in columns:
            if column['name'] == 'bracket_position':
                print(f"  {column['name']}: {column['type']} (nullable: {column['nullable']})")

if __name__ == "__main__":
    check_schema()