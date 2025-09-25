from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from flask import g, session, request, abort, redirect, url_for
import click
from typing import Optional

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')
    
    # Initialize extensions first
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'  # type: ignore
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id: str) -> Optional[object]:
        from .models import Admin
        try:
            return Admin.query.get(int(user_id))
        except Exception as e:
            # If there's a database error, rollback the session and try again
            db.session.rollback()
            try:
                return Admin.query.get(int(user_id))
            except Exception:
                # If it still fails, return None to indicate no user is logged in
                return None
    
    # Import models within app context to avoid circular imports
    with app.app_context():
        # Import and register blueprints
        from app.routes import main
        from app.auth import auth
        from .team_deletion_routes import team_deletion_bp
        app.register_blueprint(main)
        app.register_blueprint(auth, url_prefix='/auth')
        app.register_blueprint(team_deletion_bp, url_prefix='/api')
        
        # Create tables
        db.create_all()
        
        # Seed default sports into database if not present
        from .models import Sport
        default_sports = [
            ('soccer', 'Soccer', 'Association football'),
            ('netball', 'Netball', 'Netball sport'),
            ('volleyball', 'Volleyball', 'Volleyball sport'),
            ('darts', 'Darts', 'Darts game'),
            ('snooker', 'Snooker', 'Snooker game'),
        ]
        existing = {s.code for s in Sport.query.all()}
        for code, name, description in default_sports:
            if code not in existing:
                sport = Sport(code=code, name=name, description=description)
                db.session.add(sport)
        if db.session.new:
            db.session.commit()

        # Ensure required admin accounts exist
        from .models import Admin
        # Create Head Admin if not exists
        head_admin = Admin.query.filter_by(admin_type='head').first()
        if not head_admin:
            head_admin = Admin()
            head_admin.username = 'admin'
            head_admin.email = 'admin@saimsa2025.local'
            head_admin.admin_type = 'head'
            head_admin.set_password('admin123')
            db.session.add(head_admin)
            db.session.commit()

        # Expose current selected sport per request
        @app.before_request
        def _inject_selected_sport():
            g.selected_sport = None
            sport_id = session.get('selected_sport_id')
            if sport_id:
                from .models import Sport
                g.selected_sport = Sport.query.get(sport_id)

        @app.context_processor
        def inject_sport_context():
            from .models import Sport
            try:
                sports = Sport.query.order_by(Sport.name.asc()).all()
            except Exception:
                sports = []
            selected_id = session.get('selected_sport_id')
            selected = None
            for s in sports:
                if s.id == selected_id:
                    selected = s
                    break
            return dict(
                sports=sports,
                selected_sport_id=selected_id,
                selected_sport=selected,
            )

        @app.before_request
        def _require_login_for_writes():
            # When logged out, only allow viewing (GET/HEAD/OPTIONS). Any write requires login.
            if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
                # Allow auth endpoints to function
                if request.blueprint == 'auth':
                    return None
                if not current_user.is_authenticated:
                    # Redirect to login with next parameter
                    return redirect(url_for('auth.login', next=request.url))
    
    # Add CLI command
    @app.cli.command("load-teams")
    @click.option('--count', default=10, help='Number of teams to create')
    @click.option('--sport-id', default=1, help='Sport ID to associate teams with')
    def load_teams_command(count: int, sport_id: int) -> None:
        """Load sample teams into the database."""
        # Import inside function to avoid circular imports
        from .models import Team
        import random
        
        team_names = [
            "Thunderbolts", "Lightning Strikes", "Diamond Divas", "Netball Ninjas",
            "Goal Getters", "Court Queens", "Shooting Stars", "Defense Dragons",
            "Swift Shadows", "Precision Players", "Ace Attackers", "Net Force",
            "Velocity Vixens", "Dynamo Divas", "Power Play", "Elite Eagles",
            "Phoenix Flyers", "Titanium Tigers", "Rebel Raptors", "Supreme Strikers"
        ]
        
        coaches = [
            "Sarah Johnson", "Michael Chen", "Emma Williams", "David Brown",
            "Lisa Rodriguez", "James Wilson", "Maria Garcia", "Robert Smith",
            "Jennifer Lee", "Thomas Anderson", "Susan Taylor", "Christopher Martin",
            "Amanda White", "Daniel Clark", "Jessica Harris", "Kevin Lewis",
            "Nicole King", "Andrew Scott", "Michelle Young", "Brian Walker"
        ]
        
        teams_created = 0
        for i in range(min(count, len(team_names))):
            # Check if team already exists
            existing_team = Team.query.filter_by(name=team_names[i]).first()
            if not existing_team:
                team = Team(
                    name=team_names[i],
                    coach=coaches[i] if i < len(coaches) else "Coach",
                    sport_id=sport_id
                )
                db.session.add(team)
                teams_created += 1
        
        db.session.commit()
        print(f"Created {teams_created} new teams for sport ID {sport_id}.")
    
    # Add CLI command to test match ID assignment
    @app.cli.command("test-match-ids")
    def test_match_id_assignment() -> None:
        """Test that match ID assignment works correctly."""
        from datetime import datetime, timedelta
        from .models import Match, Team, Sport
        from .services.match_id_service import MatchIdService
        
        # Clear any existing matches for clean test
        Match.query.delete()
        db.session.commit()
        
        # Create test sport and teams if they don't exist
        sport = Sport.query.filter_by(code='soccer').first()
        if not sport:
            sport = Sport(name='Soccer', code='soccer')
            db.session.add(sport)
            db.session.commit()
        
        team1 = Team.query.filter_by(name='Test Team 1').first()
        if not team1:
            team1 = Team(name='Test Team 1', sport_id=sport.id)
            db.session.add(team1)
        
        team2 = Team.query.filter_by(name='Test Team 2').first()
        if not team2:
            team2 = Team(name='Test Team 2', sport_id=sport.id)
            db.session.add(team2)
        
        team3 = Team.query.filter_by(name='Test Team 3').first()
        if not team3:
            team3 = Team(name='Test Team 3', sport_id=sport.id)
            db.session.add(team3)
        
        db.session.commit()
        
        # Get available venues for even distribution
        venues = Venue.query.filter_by(is_active=True).all()
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues]
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        # Select venues for test matches
        location1 = random.choice(locations)
        venue_id1 = None
        if venues:
            selected_venue1 = min(venues, key=lambda v: venue_usage[v.id])
            location1 = selected_venue1.name
            venue_id1 = selected_venue1.id
            venue_usage[selected_venue1.id] += 1
        
        location2 = random.choice(locations)
        venue_id2 = None
        if venues:
            selected_venue2 = min(venues, key=lambda v: venue_usage[v.id])
            location2 = selected_venue2.name
            venue_id2 = selected_venue2.id
            venue_usage[selected_venue2.id] += 1
        
        location3 = random.choice(locations)
        venue_id3 = None
        if venues:
            selected_venue3 = min(venues, key=lambda v: venue_usage[v.id])
            location3 = selected_venue3.name
            venue_id3 = selected_venue3.id
            venue_usage[selected_venue3.id] += 1
        
        # Create test matches with different dates
        # Oldest match (should get highest ID with newest-first assignment)
        match1 = Match(
            date=datetime.now() - timedelta(days=2),
            location=location1,
            home_team_id=team1.id,
            away_team_id=team2.id,
            status='scheduled',
            venue_id=venue_id1
        )
        db.session.add(match1)
        
        # Middle match
        match2 = Match(
            date=datetime.now() - timedelta(days=1),
            location=location2,
            home_team_id=team2.id,
            away_team_id=team3.id,
            status='scheduled',
            venue_id=venue_id2
        )
        db.session.add(match2)
        
        # Newest match (should get ID 1 with newest-first assignment)
        match3 = Match(
            date=datetime.now(),
            location=location3,
            home_team_id=team1.id,
            away_team_id=team3.id,
            status='scheduled',
            venue_id=venue_id3
        )
        db.session.add(match3)
        
        db.session.commit()
        
        # Assign sequential match IDs (newest first)
        count = MatchIdService.assign_sequential_match_ids_newest_first()
        print(f"Assigned match IDs to {count} matches")
        
        # Verify the assignment
        matches = Match.query.order_by(Match.date.desc()).all()
        for i, match in enumerate(matches, start=1):
            print(f"Match {i} (newest first): ID={match.match_id}, Date={match.date}")
            assert match.match_id == i, f"Expected ID {i}, got {match.match_id}"
        
        print("All tests passed! Match ID assignment is working correctly.")
        
        # Clean up test data
        Match.query.delete()
        Team.query.filter(Team.name.like('Test Team%')).delete()
        db.session.commit()
    
    return app