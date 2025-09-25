#!/usr/bin/env python3
"""
Test script to check knockout bracket advancement functionality
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock the app module and db object
class MockDB:
    def __init__(self):
        pass

# Create a mock app module
import types
import sys

mock_app = types.ModuleType('app')
mock_app.db = MockDB()
sys.modules['app'] = mock_app

# Also mock the models module
mock_models = types.ModuleType('app.models')
setattr(mock_models, 'Match', None)
setattr(mock_models, 'Team', None)
setattr(mock_models, 'Venue', None)
sys.modules['app.models'] = mock_models

# Mock the typing module imports
import types
import sys

# Now we can import the KnockoutService
try:
    from knockout_service import KnockoutService
    print("Successfully imported KnockoutService")
    
    # Test the is_power_of_2 function
    print("Testing is_power_of_2 function:")
    test_cases = [
        (1, True),
        (2, True),
        (4, True),
        (8, True),
        (16, True),
        (0, False),
        (3, False),
        (5, False),
        (6, False),
        (7, False),
        (9, False),
        (10, False)
    ]
    
    all_passed = True
    for value, expected in test_cases:
        result = KnockoutService.is_power_of_2(value)
        if result == expected:
            print(f"  {value}: {result} ✓")
        else:
            print(f"  {value}: {result} ✗ (expected {expected})")
            all_passed = False
    
    if all_passed:
        print("All is_power_of_2 tests passed!")
    else:
        print("Some is_power_of_2 tests failed!")
    
    # Check if the advance_play_in_winners_to_main_bracket method exists
    if hasattr(KnockoutService, 'advance_play_in_winners_to_main_bracket'):
        print("advance_play_in_winners_to_main_bracket method exists ✓")
    else:
        print("advance_play_in_winners_to_main_bracket method does not exist ✗")
        
except Exception as e:
    print(f"Error importing or testing KnockoutService: {e}")
    import traceback
    traceback.print_exc()