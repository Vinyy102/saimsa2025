#!/usr/bin/env python3
"""
Comprehensive test to verify all fixes work together
"""

import sys
import os
import uuid
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

# Set up Flask application context
from app import create_app
app = create_app()

with app.app_context():
    from app.services.group_stage_service import GroupStageService
    from app.models import Team, Match
    from app import db
    from datetime import datetime

    def test_soccer_groups():
        """Test that soccer generates exactly 8 groups"""
        print("Testing soccer group generation...")
        
        # Create unique test teams
        unique_id = f"soccer-{str(uuid.uuid4())[:8]}"
        teams = []
        for i in range(16):  # 16 teams to ensure multiple teams per group
            team = Team(
                name=f"Team {unique_id}-{i+1}",
                coach=f"Coach {unique_id}-{i+1}",
                sport_id=1  # Assuming soccer
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        team_ids = [team.id for team in teams]
        
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],
                sport_code='soccer'
            )
            
            # Check that we have exactly 8 groups
            if result['num_groups'] == 8:
                print(f"✅ Soccer: Generated exactly 8 groups (sizes: {result['group_sizes']})")
                success = True
            else:
                print(f"❌ Soccer: Generated {result['num_groups']} groups instead of 8")
                success = False
            
            # Check that matches were created with datetime.min
            matches = Match.query.filter(
                Match.stage == 'group',
                Match.home_team_id.in_(team_ids)
            ).all()
            
            if len(matches) > 0:
                matches_with_min_time = sum(1 for match in matches if match.date == datetime.min)
                if matches_with_min_time == len(matches):
                    print(f"✅ Soccer: All {len(matches)} matches created without time scheduling")
                else:
                    print(f"❌ Soccer: Only {matches_with_min_time}/{len(matches)} matches without time scheduling")
                    success = False
            else:
                print("❌ Soccer: No matches generated")
                success = False
            
            # Clean up
            for match in matches:
                db.session.delete(match)
            for team in teams:
                db.session.delete(team)
            db.session.commit()
            
            return success
            
        except Exception as e:
            print(f"❌ Soccer test failed: {e}")
            # Clean up in case of error
            try:
                db.session.rollback()
            except:
                pass
            return False

    def test_snooker_groups():
        """Test that snooker generates exactly 8 groups"""
        print("Testing snooker group generation...")
        
        # Create unique test teams
        unique_id = f"snooker-{str(uuid.uuid4())[:8]}"
        teams = []
        for i in range(16):  # 16 teams to ensure multiple teams per group
            team = Team(
                name=f"Team {unique_id}-{i+1}",
                coach=f"Coach {unique_id}-{i+1}",
                sport_id=1  # Assuming snooker
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        team_ids = [team.id for team in teams]
        
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],
                sport_code='snooker'
            )
            
            # Check that we have exactly 8 groups
            if result['num_groups'] == 8:
                print(f"✅ Snooker: Generated exactly 8 groups (sizes: {result['group_sizes']})")
                success = True
            else:
                print(f"❌ Snooker: Generated {result['num_groups']} groups instead of 8")
                success = False
            
            # Check that matches were created with datetime.min
            matches = Match.query.filter(
                Match.stage == 'group',
                Match.home_team_id.in_(team_ids)
            ).all()
            
            if len(matches) > 0:
                matches_with_min_time = sum(1 for match in matches if match.date == datetime.min)
                if matches_with_min_time == len(matches):
                    print(f"✅ Snooker: All {len(matches)} matches created without time scheduling")
                else:
                    print(f"❌ Snooker: Only {matches_with_min_time}/{len(matches)} matches without time scheduling")
                    success = False
            else:
                print("❌ Snooker: No matches generated")
                success = False
            
            # Clean up
            for match in matches:
                db.session.delete(match)
            for team in teams:
                db.session.delete(team)
            db.session.commit()
            
            return success
            
        except Exception as e:
            print(f"❌ Snooker test failed: {e}")
            # Clean up in case of error
            try:
                db.session.rollback()
            except:
                pass
            return False

    def test_snooker_doubles_groups():
        """Test that snooker doubles generates exactly 8 groups"""
        print("Testing snooker doubles group generation...")
        
        # Create unique test teams
        unique_id = f"snooker_doubles-{str(uuid.uuid4())[:8]}"
        teams = []
        for i in range(16):  # 16 teams to ensure multiple teams per group
            team = Team(
                name=f"Team {unique_id}-{i+1}",
                coach=f"Coach {unique_id}-{i+1}",
                sport_id=1  # Assuming snooker doubles
            )
            db.session.add(team)
            teams.append(team)
        
        db.session.commit()
        
        team_ids = [team.id for team in teams]
        
        try:
            result = GroupStageService.generate_group_stage(
                team_ids=team_ids,
                venue_ids=[],
                sport_code='snooker_doubles'
            )
            
            # Check that we have exactly 8 groups
            if result['num_groups'] == 8:
                print(f"✅ Snooker Doubles: Generated exactly 8 groups (sizes: {result['group_sizes']})")
                success = True
            else:
                print(f"❌ Snooker Doubles: Generated {result['num_groups']} groups instead of 8")
                success = False
            
            # Check that matches were created with datetime.min
            matches = Match.query.filter(
                Match.stage == 'group',
                Match.home_team_id.in_(team_ids)
            ).all()
            
            if len(matches) > 0:
                matches_with_min_time = sum(1 for match in matches if match.date == datetime.min)
                if matches_with_min_time == len(matches):
                    print(f"✅ Snooker Doubles: All {len(matches)} matches created without time scheduling")
                else:
                    print(f"❌ Snooker Doubles: Only {matches_with_min_time}/{len(matches)} matches without time scheduling")
                    success = False
            else:
                print("❌ Snooker Doubles: No matches generated")
                success = False
            
            # Clean up
            for match in matches:
                db.session.delete(match)
            for team in teams:
                db.session.delete(team)
            db.session.commit()
            
            return success
            
        except Exception as e:
            print(f"❌ Snooker Doubles test failed: {e}")
            # Clean up in case of error
            try:
                db.session.rollback()
            except:
                pass
            return False

    if __name__ == "__main__":
        print("COMPREHENSIVE TEST - VERIFYING ALL FIXES")
        print("=" * 50)
        
        # Run all tests
        soccer_success = test_soccer_groups()
        print()
        snooker_success = test_snooker_groups()
        print()
        snooker_doubles_success = test_snooker_doubles_groups()
        print()
        
        print("=" * 50)
        print("FINAL RESULTS:")
        print(f"✅ Soccer test: {'PASSED' if soccer_success else 'FAILED'}")
        print(f"✅ Snooker test: {'PASSED' if snooker_success else 'FAILED'}")
        print(f"✅ Snooker Doubles test: {'PASSED' if snooker_doubles_success else 'FAILED'}")
        
        if soccer_success and snooker_success and snooker_doubles_success:
            print("\n🎉 ALL TESTS PASSED!")
            print("All fixes have been successfully implemented and verified.")
        else:
            print("\n❌ SOME TESTS FAILED!")
            print("There are still issues that need to be addressed.")