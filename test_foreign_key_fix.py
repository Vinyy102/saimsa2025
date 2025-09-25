#!/usr/bin/env python3
"""
Test script to verify the foreign key constraint fix for tournament deletion.
This script tests that the clear_all_tournaments_and_matches method properly handles
the tournament_teams association table before deleting tournaments.
"""

import sys
import os

def test_foreign_key_fix():
    """
    Test that the tournament service fix properly handles foreign key constraints.
    """
    print("Testing foreign key constraint fix...")
    
    # Read the tournament service file directly
    tournament_service_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'tournament_service.py')
    
    try:
        with open(tournament_service_path, 'r') as f:
            source = f.read()
        print("✓ TournamentService file read successfully")
    except Exception as e:
        print(f"✗ Failed to read TournamentService file: {e}")
        return False
    
    # Find the clear_all_tournaments_and_matches method
    method_start = source.find("def clear_all_tournaments_and_matches")
    if method_start == -1:
        print("✗ Could not find clear_all_tournaments_and_matches method")
        return False
    
    # Find the end of the method (next method or end of file)
    next_method = source.find("def ", method_start + 1)
    if next_method == -1:
        method_source = source[method_start:]
    else:
        method_source = source[method_start:next_method]
    
    print("✓ Found clear_all_tournaments_and_matches method")
    
    # Check that the method properly handles the tournament_teams association table
    if 'tournament_teams.delete()' in method_source:
        print("✓ Found proper handling of tournament_teams association table")
    else:
        print("✗ No proper handling of tournament_teams association table found")
        return False
    
    # Check that we're importing the tournament_teams table
    if 'tournament_teams' in method_source and 'from ..models import' in method_source:
        print("✓ Found import of tournament_teams association table")
    else:
        print("✗ No import of tournament_teams association table found")
        return False
    
    # Check the order of operations (matches -> tournament_teams -> tournaments)
    matches_delete_pos = method_source.find('Match).delete(')
    tournament_teams_pos = method_source.find('tournament_teams.delete(')
    tournaments_delete_pos = method_source.find('Tournament).delete(')
    
    if (matches_delete_pos != -1 and tournament_teams_pos != -1 and tournaments_delete_pos != -1 and
        matches_delete_pos < tournament_teams_pos < tournaments_delete_pos):
        print("✓ Operations in correct order: matches -> tournament_teams -> tournaments")
    else:
        print("✗ Operations not in correct order")
        return False
    
    # Check that we're not using begin_nested() or other transaction context managers
    if 'begin_nested()' not in method_source and 'with db.session.begin(' not in method_source:
        print("✓ Not using problematic transaction context managers")
    else:
        print("✗ Still using problematic transaction context managers")
        return False
    
    print("Test completed successfully!")
    return True

if __name__ == "__main__":
    test_foreign_key_fix()