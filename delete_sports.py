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
        # Get all sports from the database
        all_sports = Sport.query.all()
        
        if not all_sports:
            print("No sports found in the database.")
            return
        
        print("Available sports in the database:")
        print("=" * 50)
        for i, sport in enumerate(all_sports, 1):
            teams_count = Team.query.filter_by(sport_id=sport.id).count()
            tournaments_count = Tournament.query.filter_by(sport_id=sport.id).count()
            print(f"{i:2d}. {sport.name} ({sport.code}) - {teams_count} teams, {tournaments_count} tournaments")
        
        print("\n" + "=" * 50)
        print("Options:")
        print("1. Delete specific sports by entering their numbers (comma-separated)")
        print("2. Delete all sports (type 'all')")
        print("3. Cancel (press Enter)")
        
        choice = input("\nEnter your choice: ").strip()
        
        if not choice:
            print("Deletion cancelled.")
            return
        
        if choice.lower() == 'all':
            print("\nWARNING: You are about to delete ALL sports and their associated records!")
            confirm = input("Are you absolutely sure? Type 'DELETE ALL' to confirm: ")
            if confirm != 'DELETE ALL':
                print("Deletion cancelled.")
                return
            sports_to_delete = all_sports
        else:
            # Parse the selected sport numbers
            try:
                selected_indices = [int(x.strip()) for x in choice.split(',')]
                sports_to_delete = []
                for idx in selected_indices:
                    if 1 <= idx <= len(all_sports):
                        sports_to_delete.append(all_sports[idx-1])
                    else:
                        print(f"Invalid selection: {idx}")
                        return
            except ValueError:
                print("Invalid input. Please enter numbers separated by commas.")
                return
        
        if not sports_to_delete:
            print("No sports selected for deletion.")
            return
        
        print("\nSports to be deleted:")
        print("=" * 40)
        for sport in sports_to_delete:
            print(f"{sport.id}: {sport.name} ({sport.code})")
            
            # Check if sport has any teams
            teams = Team.query.filter_by(sport_id=sport.id).count()
            if teams:
                print(f"  - Warning: {teams} teams associated with this sport")
            
            # Check if sport has any tournaments
            tournaments = Tournament.query.filter_by(sport_id=sport.id).count()
            if tournaments:
                print(f"  - Warning: {tournaments} tournaments associated with this sport")
        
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
