from app import create_app, db
from app.models import Tournament, Sport, Team, Admin
from app.services.group_stage_service import GroupStageService
from datetime import datetime, timedelta
import uuid

app = create_app()

with app.app_context():
    # Create a test admin if none exists
    admin = Admin.query.first()
    if not admin:
        from werkzeug.security import generate_password_hash
        admin = Admin(
            username="test_admin",
            email="test@example.com",
            password_hash=generate_password_hash("password"),
            admin_type="head"
        )
        db.session.add(admin)
        db.session.commit()
    
    # Create a test sport
    sport = Sport.query.first()
    if not sport:
        sport = Sport(name="Test Sport", code="test")
        db.session.add(sport)
        db.session.commit()
    
    # Create test teams with unique names
    unique_id = str(uuid.uuid4())[:8]
    teams = []
    for i in range(8):
        team_name = f"Test Team {unique_id}-{i+1}"
        # Check if team already exists
        existing_team = Team.query.filter_by(name=team_name).first()
        if not existing_team:
            team = Team(name=team_name, sport_id=sport.id)
            db.session.add(team)
            teams.append(team)
        else:
            teams.append(existing_team)
    
    db.session.commit()
    
    # Get team IDs
    team_ids = [team.id for team in teams]
    
    # Create a test tournament
    start_date = datetime.now() + timedelta(days=1)
    end_date = start_date + timedelta(days=30)
    
    tournament = Tournament(
        name=f"Test Group Stage Tournament {unique_id}",
        description="Test tournament for group stage",
        sport_id=sport.id,
        start_date=start_date,
        end_date=end_date,
        status='ongoing',
        created_by_id=admin.id
    )
    db.session.add(tournament)
    db.session.flush()  # Get the tournament ID without committing
    
    # Add teams to tournament
    for team in teams:
        tournament.teams.append(team)
    
    db.session.commit()
    
    # Test the group stage generation with tournament_id
    result = GroupStageService.generate_group_stage(
        team_ids=team_ids,
        start_date=start_date,
        tournament_id=tournament.id
    )
    
    print(f"Generated {result['fixtures_created']} matches")
    
    # Check if matches are associated with the tournament
    from app.models import Match
    tournament_matches = Match.query.filter_by(tournament_id=tournament.id).all()
    print(f"Tournament has {len(tournament_matches)} matches")
    
    orphaned_matches = Match.query.filter(Match.tournament_id.is_(None)).all()
    print(f"Orphaned matches: {len(orphaned_matches)}")