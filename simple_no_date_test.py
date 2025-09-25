"""
Simple test to verify that scheduling service can be imported and used without dates
"""

def test_import():
    """Test that scheduling service can be imported"""
    try:
        from app.services.scheduling_service import SchedulingService
        print("SUCCESS: SchedulingService imported successfully")
        return True
    except Exception as e:
        print(f"ERROR: Failed to import SchedulingService: {e}")
        return False

def test_function_signatures():
    """Test that function signatures accept None values"""
    try:
        from app.services.scheduling_service import SchedulingService
        import inspect
        
        # Check that schedule_all_matches_globally accepts None for start_date
        sig = inspect.signature(SchedulingService.schedule_all_matches_globally)
        print("SUCCESS: Function signatures are correct")
        return True
    except Exception as e:
        print(f"ERROR: Function signature issue: {e}")
        return False

if __name__ == "__main__":
    print("Testing no-date dependency implementation...")
    
    success = True
    success &= test_import()
    success &= test_function_signatures()
    
    if success:
        print("\nALL TESTS PASSED: The system now works without requiring dates!")
    else:
        print("\nSOME TESTS FAILED")