import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the Flask app environment variable
os.environ['FLASK_APP'] = 'app/run_app.py'

from app import create_app, db
from app.models import Sport, Team, Tournament, Match

app = create_app()

def delete_sports():
    with app.app_context():
        # List of sport codes to delete
        sport_codes_to_delete = ['test', 'test2', 'table_tennis_all', 'soccer_40_plus', 'lawn_tennis_all']
        
        print("Sports to be deleted:")
        print("=" * 40)
        
        sports_to_delete = []
        for code in sport_codes_to_delete:
            sport = Sport.query.filter_by(code=code).first()
            if sport:
                sports_to_delete.append(sport)
                print(f"{sport.id}: {sport.name} ({sport.code})")
                
                # Check if sport has any teams
                teams = Team.query.filter_by(sport_id=sport.id).count()
                if teams:
                    print(f"  - Warning: {teams} teams associated with this sport")
                
                # Check if sport has any tournaments
                tournaments = Tournament.query.filter_by(sport_id=sport.id).count()
                if tournaments:
                    print(f"  - Warning: {tournaments} tournaments associated with this sport")
            else:
                print(f"Sport with code '{code}' not found")
        
        # Confirm deletion
        print("\nNote: This will also delete all associated teams, tournaments, and matches.")
        confirm = input("\nAre you sure you want to delete these sports? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Deletion cancelled.")
            return
        
        # Delete the sports and their associated records
        deleted_count = 0
        for sport in sports_to_delete:
            try:
                print(f"Deleting {sport.name} ({sport.code}) and associated records...")
                
                # Get tournament IDs for this sport
                tournament_ids = [t.id for t in Tournament.query.filter_by(sport_id=sport.id).all()]
                
                if tournament_ids:
                    # Delete matches for all tournaments of this sport
                    Match.query.filter(Match.tournament_id.in_(tournament_ids)).delete(synchronize_session=False)
                    
                    # Delete tournament-team associations first
                    from app.models import tournament_teams
                    db.session.execute(tournament_teams.delete().where(tournament_teams.c.tournament_id.in_(tournament_ids)))
                
                # Delete associated tournaments
                Tournament.query.filter_by(sport_id=sport.id).delete(synchronize_session=False)
                
                # Delete associated teams
                Team.query.filter_by(sport_id=sport.id).delete(synchronize_session=False)
                
                # Delete the sport
                db.session.delete(sport)
                db.session.commit()
                print(f"✓ Deleted: {sport.name} ({sport.code}) and all associated records")
                deleted_count += 1
            except Exception as e:
                db.session.rollback()
                print(f"✗ Failed to delete {sport.name}: {e}")
                print(f"Error details: {type(e).__name__}: {str(e)}")
        
        print(f"\nTotal sports deleted: {deleted_count}")

if __name__ == "__main__":
    delete_sports()
