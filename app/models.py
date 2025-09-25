from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from app import db

class Sport(db.Model):
    __tablename__ = 'sports'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    teams = db.relationship('Team', backref='sport', lazy=True, cascade='all, delete-orphan')
    tournaments = db.relationship('Tournament', backref='sport', lazy=True)
    venues = db.relationship('Venue', secondary='venue_sports', back_populates='sports')
    admins = db.relationship('Admin', backref='sport', lazy=True)
    
    def __repr__(self):
        return f'<Sport {self.name}>'

class Team(db.Model):
    __tablename__ = 'teams'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    coach = db.Column(db.String(100))
    sport_id = db.Column(db.Integer, db.ForeignKey('sports.id'), nullable=False)
    country = db.Column(db.String(100))  # New column for country
    municipality = db.Column(db.String(100))  # New column for municipality
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    home_matches = db.relationship('Match', foreign_keys='Match.home_team_id', backref='home_team', lazy=True)
    away_matches = db.relationship('Match', foreign_keys='Match.away_team_id', backref='away_team', lazy=True)
    players = db.relationship('Player', backref='team', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Team {self.name}>'

class Player(db.Model):
    __tablename__ = 'players'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(50))
    number = db.Column(db.Integer)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=False)
    
    def __repr__(self):
        return f'<Player {self.name}>'

class Tournament(db.Model):
    __tablename__ = 'tournaments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    sport_id = db.Column(db.Integer, db.ForeignKey('sports.id'), nullable=False)
    start_date = db.Column(db.DateTime, nullable=True, default=datetime.utcnow)  # Made optional but with default
    end_date = db.Column(db.DateTime, nullable=True, default=lambda: datetime.utcnow() + timedelta(days=30))    # Made optional but with default
    registration_deadline = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='planning')
    max_teams = db.Column(db.Integer)
    min_teams = db.Column(db.Integer)
    group_stage_enabled = db.Column(db.Boolean, default=True)
    knockout_stage_enabled = db.Column(db.Boolean, default=True)
    third_place_match = db.Column(db.Boolean, default=False)
    is_finished = db.Column(db.Boolean, default=False, nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False)
    
    # Relationships
    matches = db.relationship('Match', backref='tournament', lazy=True)
    teams = db.relationship('Team', secondary='tournament_teams', backref='tournaments')
    creator = db.relationship('Admin', foreign_keys=[created_by_id], overlaps="created_tournaments")
    
    def __repr__(self):
        return f'<Tournament {self.name}>'

# Association table for tournament-teams many-to-many relationship
tournament_teams = db.Table('tournament_teams',
    db.Column('tournament_id', db.Integer, db.ForeignKey('tournaments.id'), primary_key=True),
    db.Column('team_id', db.Integer, db.ForeignKey('teams.id'), primary_key=True)
)

# Association table for venue-tournaments many-to-many relationship
venue_tournaments = db.Table('venue_tournaments',
    db.Column('venue_id', db.Integer, db.ForeignKey('venues.id'), primary_key=True),
    db.Column('tournament_id', db.Integer, db.ForeignKey('tournaments.id'), primary_key=True)
)

# Association table for venue-sports many-to-many relationship
venue_sports = db.Table('venue_sports',
    db.Column('venue_id', db.Integer, db.ForeignKey('venues.id'), primary_key=True),
    db.Column('sport_id', db.Integer, db.ForeignKey('sports.id'), primary_key=True)
)

class Venue(db.Model):
    __tablename__ = 'venues'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200))
    capacity = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('admins.id'))
    # sport_id foreign key removed to support multiple sports per venue
    
    # Relationships
    matches = db.relationship('Match', backref='venue', lazy=True)
    tournaments = db.relationship('Tournament', secondary='venue_tournaments', backref='venues')
    sports = db.relationship('Sport', secondary='venue_sports', back_populates='venues')
    venue_creator = db.relationship('Admin', foreign_keys=[created_by_id], overlaps="created_venues")
    
    def __repr__(self):
        return f'<Venue {self.name}>'

class Match(db.Model):
    __tablename__ = 'matches'
    
    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, unique=True, nullable=True)  # Sequential match ID
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200))
    home_team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=True)
    away_team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=True)
    home_score = db.Column(db.Integer)
    away_score = db.Column(db.Integer)
    status = db.Column(db.String(20), default='scheduled')
    stage = db.Column(db.String(50))  # group, knockout, quarterfinal, semifinal, final
    group_name = db.Column(db.String(50))
    round_number = db.Column(db.Integer)
    match_day = db.Column(db.String(50))
    is_knockout = db.Column(db.Boolean, default=False)
    bracket_position = db.Column(db.String(50))
    is_third_place = db.Column(db.Boolean, default=False)
    venue_id = db.Column(db.Integer, db.ForeignKey('venues.id'))
    tournament_id = db.Column(db.Integer, db.ForeignKey('tournaments.id'))
    venue_specific_match_number = db.Column(db.Integer, nullable=True)  # Venue-specific match number
    
    def __repr__(self):
        return f'<Match {self.home_team.name} vs {self.away_team.name}>'
    
    # Ensure home_team_id != away_team_id (only when both are not None)
    __table_args__ = (db.CheckConstraint('home_team_id IS NULL OR away_team_id IS NULL OR home_team_id != away_team_id'),)

class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    admin_type = db.Column(db.String(20), default='sporting')  # head, managing, sporting
    sport_id = db.Column(db.Integer, db.ForeignKey('sports.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('admins.id'))
    
    # Relationships
    created_admins = db.relationship('Admin', backref=db.backref('created_by', remote_side=[id]))
    created_venues = db.relationship('Venue', backref='admin_creator', overlaps="venue_creator")
    created_tournaments = db.relationship('Tournament', backref='admin_creator', overlaps="creator")
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_head_admin(self):
        return self.admin_type == 'head'
    
    def is_managing_admin(self):
        return self.admin_type == 'managing'
    
    def is_sporting_admin(self):
        return self.admin_type == 'sporting'
    
    def can_manage_admins(self):
        return self.is_head_admin() or self.is_managing_admin()
    
    def can_manage_sport(self, sport_code):
        if self.is_head_admin():
            return True
        elif self.is_managing_admin() or self.is_sporting_admin():
            return self.sport and self.sport.code == sport_code
        return False
    
    def can_update_scores(self, sport_code):
        if self.is_head_admin():
            return True
        elif self.is_managing_admin() or self.is_sporting_admin():
            return self.sport and self.sport.code == sport_code
        return False
    
    def __repr__(self):
        return f'<Admin {self.username}>'

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=True)
    action = db.Column(db.String(50), nullable=False)  # CREATE, UPDATE, DELETE, etc.
    entity_type = db.Column(db.String(50), nullable=False)  # Team, Match, Tournament, etc.
    entity_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text)  # JSON string with additional details
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6 address
    
    # Relationships
    user = db.relationship('Admin', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action} {self.entity_type} {self.entity_id}>'
    
    def to_dict(self):
        """Convert audit log entry to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'user_id': self.user_id,
            'action': self.action,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'details': self.details,
            'ip_address': self.ip_address
        }

class Event(db.Model):
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    sport_id = db.Column(db.Integer, db.ForeignKey('sports.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    time = db.Column(db.Time, nullable=True)
    location = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('admins.id'), nullable=False)
    
    # Relationships
    sport = db.relationship('Sport', backref='events')
    creator = db.relationship('Admin', foreign_keys=[created_by_id])
    
    def __repr__(self):
        return f'<Event {self.name}>'
