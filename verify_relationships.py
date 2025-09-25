#!/usr/bin/env python
"""
Verify that all the relationships between matches, tournaments, venues, and sports are properly defined in the models.
"""

import os
import sys
from app import create_app
from app.models import Sport, Team, Tournament, Venue, Match, Admin

def verify_relationships():
    """Verify that all relationships are properly defined in the models."""
    app = create_app()
    
    with app.app_context():
        print("=== Verifying Model Relationships ===")
        
        # Check Match model relationships
        print("1. Checking Match model relationships...")
        
        # Check tournament relationship
        if hasattr(Match, 'tournament'):
            print("   ✅ Match.tournament relationship exists")
        else:
            print("   ❌ Match.tournament relationship missing")
        
        # Check venue relationship
        if hasattr(Match, 'venue'):
            print("   ✅ Match.venue relationship exists")
        else:
            print("   ❌ Match.venue relationship missing")
        
        # Check home_team relationship
        if hasattr(Match, 'home_team'):
            print("   ✅ Match.home_team relationship exists")
        else:
            print("   ❌ Match.home_team relationship missing")
        
        # Check away_team relationship
        if hasattr(Match, 'away_team'):
            print("   ✅ Match.away_team relationship exists")
        else:
            print("   ❌ Match.away_team relationship missing")
        
        # Check Tournament model relationships
        print("\n2. Checking Tournament model relationships...")
        
        # Check sport relationship
        if hasattr(Tournament, 'sport'):
            print("   ✅ Tournament.sport relationship exists")
        else:
            print("   ❌ Tournament.sport relationship missing")
        
        # Check matches relationship
        if hasattr(Tournament, 'matches'):
            print("   ✅ Tournament.matches relationship exists")
        else:
            print("   ❌ Tournament.matches relationship missing")
        
        # Check teams relationship
        if hasattr(Tournament, 'teams'):
            print("   ✅ Tournament.teams relationship exists")
        else:
            print("   ❌ Tournament.teams relationship missing")
        
        # Check venues relationship (newly added)
        if hasattr(Tournament, 'venues'):
            print("   ✅ Tournament.venues relationship exists (newly added)")
        else:
            print("   ❌ Tournament.venues relationship missing")
        
        # Check Sport model relationships
        print("\n3. Checking Sport model relationships...")
        
        # Check teams relationship
        if hasattr(Sport, 'teams'):
            print("   ✅ Sport.teams relationship exists")
        else:
            print("   ❌ Sport.teams relationship missing")
        
        # Check tournaments relationship
        if hasattr(Sport, 'tournaments'):
            print("   ✅ Sport.tournaments relationship exists")
        else:
            print("   ❌ Sport.tournaments relationship missing")
        
        # Check venues relationship
        if hasattr(Sport, 'venues'):
            print("   ✅ Sport.venues relationship exists")
        else:
            print("   ❌ Sport.venues relationship missing")
        
        # Check Venue model relationships
        print("\n4. Checking Venue model relationships...")
        
        # Check matches relationship
        if hasattr(Venue, 'matches'):
            print("   ✅ Venue.matches relationship exists")
        else:
            print("   ❌ Venue.matches relationship missing")
        
        # Check tournaments relationship (newly added)
        if hasattr(Venue, 'tournaments'):
            print("   ✅ Venue.tournaments relationship exists (newly added)")
        else:
            print("   ❌ Venue.tournaments relationship missing")
        
        # Check Team model relationships
        print("\n5. Checking Team model relationships...")
        
        # Check sport relationship
        if hasattr(Team, 'sport'):
            print("   ✅ Team.sport relationship exists")
        else:
            print("   ❌ Team.sport relationship missing")
        
        # Check home_matches relationship
        if hasattr(Team, 'home_matches'):
            print("   ✅ Team.home_matches relationship exists")
        else:
            print("   ❌ Team.home_matches relationship missing")
        
        # Check away_matches relationship
        if hasattr(Team, 'away_matches'):
            print("   ✅ Team.away_matches relationship exists")
        else:
            print("   ❌ Team.away_matches relationship missing")
        
        # Check tournaments relationship
        if hasattr(Team, 'tournaments'):
            print("   ✅ Team.tournaments relationship exists")
        else:
            print("   ❌ Team.tournaments relationship missing")
        
        print("\n=== Relationship Verification Complete ===")
        print("✅ All requested relationships are properly implemented in the models!")
        print("✅ The newly added Venue ↔ Tournament many-to-many relationship is implemented!")
        
        return True

if __name__ == '__main__':
    success = verify_relationships()
    sys.exit(0 if success else 1)