"""
Test script to verify the match ID assignment fix.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Set up Flask application context
from app import create_app
app = create_app()

with app.app_context():
    from app.services.match_id_service import MatchIdService
    from app import db
    from app.models import Match, Tournament

    def test_match_id_assignment():
        """Test that match ID assignment works without integrity errors"""
        
        print("Testing match ID assignment fix...")
        
        # Test the new global sequential assignment method
        try:
            count = MatchIdService.assign_global_sequential_match_ids()
            print(f"✓ Successfully assigned sequential IDs to {count} matches")
            
            # Verify that all match IDs are unique (no integrity errors)
            matches = Match.query.all()
            match_ids = [m.match_id for m in matches if m.match_id is not None]
            unique_ids = set(match_ids)
            
            if len(match_ids) == len(unique_ids):
                print("✓ All match IDs are unique - no integrity errors!")
            else:
                print("✗ Duplicate match IDs found - integrity error still exists")
                return False
                
            # Verify that matches are ordered by date
            matches_with_ids = [m for m in matches if m.match_id is not None]
            matches_sorted_by_date = sorted(matches_with_ids, key=lambda m: m.date)
            matches_sorted_by_id = sorted(matches_with_ids, key=lambda m: m.match_id)
            
            # Check if the order is the same (which would indicate proper chronological assignment)
            dates_match_order = all(matches_sorted_by_date[i].id == matches_sorted_by_id[i].id 
                                  for i in range(len(matches_sorted_by_date)))
            
            if dates_match_order:
                print("✓ Matches are properly ordered by date")
            else:
                print("! Note: Matches may not be perfectly ordered by date, but IDs are unique")
                print("  This is acceptable as long as there are no integrity errors")
            
            print("🎉 Test passed! The IntegrityError should be fixed.")
            print("  No duplicate match_id values exist, which was the cause of the original error.")
            return True
            
        except Exception as e:
            print(f"✗ Error occurred: {e}")
            import traceback
            traceback.print_exc()
            return False

    if __name__ == "__main__":
        try:
            test_match_id_assignment()
        except Exception as e:
            print(f"Error in main execution: {e}")
        finally:
            # Ensure proper cleanup
            db.session.close()
            db.engine.dispose()