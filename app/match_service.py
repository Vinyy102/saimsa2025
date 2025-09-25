from datetime import datetime, timedelta
import random
from app import db
from app.models import Match, Team, Venue, Sport
from typing import List, Dict, Any, Optional
# Import the MatchIdService
from .match_id_service import MatchIdService

class MatchService:
    @staticmethod
    def get_sport_specific_venues(sport_id: int) -> List[Venue]:
        """
        Get all active venues that are associated with a specific sport.
        
        Args:
            sport_id: ID of the sport
            
        Returns:
            List of Venue objects associated with the sport
        """
        return Venue.query.join(Venue.sports).filter(
            Venue.is_active == True,
            Sport.id == sport_id
        ).all()
    
    @staticmethod
    def assign_venue_to_match(match: Match) -> bool:
        """
        Assign a venue to a match based on the sport of the teams.
        
        Args:
            match: Match object to assign venue to
            
        Returns:
            True if venue was assigned, False otherwise
        """
        # Get the sport ID from either home or away team (both should be from the same sport)
        sport_id = None
        if match.home_team and match.home_team.sport_id:
            sport_id = match.home_team.sport_id
        elif match.away_team and match.away_team.sport_id:
            sport_id = match.away_team.sport_id
        
        if not sport_id:
            return False
        
        # Get active venues for this specific sport using the many-to-many relationship
        venues = MatchService.get_sport_specific_venues(sport_id)
        
        if not venues:
            # If no sport-specific venues found, use any active venue
            venues = Venue.query.filter_by(is_active=True).all()
            if not venues:
                return False
        
        # Select a random venue from the available venues
        selected_venue = random.choice(venues)
        match.venue_id = selected_venue.id
        match.location = selected_venue.name
        
        return True
    
    @staticmethod
    def assign_venues_to_matches(matches: List[Match]) -> int:
        """
        Assign venues to a list of matches based on their sport.
        
        Args:
            matches: List of Match objects to assign venues to
            
        Returns:
            Number of matches that had venues assigned
        """
        assigned_count = 0
        
        for match in matches:
            if match.venue_id is None and match.status == 'scheduled':
                if MatchService.assign_venue_to_match(match):
                    assigned_count += 1
        
        # Commit changes to database
        if assigned_count > 0:
            db.session.commit()
        
        return assigned_count
    
    @staticmethod
    def generate_group_stage_fixtures(team_ids: List[int], groups: int = 2, start_date=None, match_interval_days=2):
        """
        Generate group stage matches followed by knockout rounds
        
        Args:
            team_ids: List of team IDs to include
            groups: Number of groups to create
            start_date: Start date for fixtures
            match_interval_days: Days between match rounds
        """
        if len(team_ids) < 4:
            raise ValueError("Need at least 4 teams for group stage tournament")
        
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if len(teams) != len(team_ids):
            raise ValueError("Some team IDs are invalid")
        
        # Clear existing scheduled matches
        MatchService.clear_future_fixtures()
        
        fixtures_created = 0
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Get available venues for the sport of the first team (assuming all teams are from the same sport)
        venues = []
        if teams and teams[0].sport_id:
            # Get active venues for this specific sport using the many-to-many relationship
            venues = MatchService.get_sport_specific_venues(teams[0].sport_id)
        
        # If no sport-specific venues found, fall back to all active venues
        if not venues:
            venues = Venue.query.filter_by(is_active=True).all()
            
        if venues:
            locations = [venue.name for venue in venues]
        
        # Split teams into groups
        random.shuffle(teams)
        group_size = len(teams) // groups
        groups_list = [teams[i:i + group_size] for i in range(0, len(teams), group_size)]
        
        # Generate group stage matches
        group_matches = []
        current_date = start_date
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        for group_idx, group_teams in enumerate(groups_list):
            group_name = f"Group {chr(65 + group_idx)}"  # A, B, C, etc.
            
            # Generate round-robin within group
            for i in range(len(group_teams)):
                for j in range(i + 1, len(group_teams)):
                    home_team = group_teams[i]
                    away_team = group_teams[j]
                    
                    # Select venue with least current usage for even distribution
                    location = random.choice(locations)
                    venue_id = None
                    if venues:
                        selected_venue = min(venues, key=lambda v: venue_usage[v.id])
                        location = selected_venue.name
                        venue_id = selected_venue.id
                        venue_usage[selected_venue.id] += 1
                    
                    match = Match(
                        date=current_date,
                        location=location,
                        home_team_id=home_team.id,
                        away_team_id=away_team.id,
                        status='scheduled',
                        stage='group',
                        group_name=group_name,
                        venue_id=venue_id
                    )
                    db.session.add(match)
                    group_matches.append(match)
                    fixtures_created += 1
                    
                    current_date += timedelta(days=match_interval_days)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return fixtures_created, groups_list

    @staticmethod
    def generate_knockout_fixtures(team_ids: List[int], start_date=None, match_interval_days=3):
        """
        Generate straight knockout tournament (single elimination)
        
        Args:
            team_ids: List of team IDs to include
            start_date: Start date for fixtures
            match_interval_days: Days between match rounds
        """
        if len(team_ids) < 2:
            raise ValueError("Need at least 2 teams for knockout tournament")
        
        # Check if number of teams is power of 2, if not, add byes
        num_teams = len(team_ids)
        next_power_of_2 = 1
        while next_power_of_2 < num_teams:
            next_power_of_2 *= 2
        
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if len(teams) != len(team_ids):
            raise ValueError("Some team IDs are invalid")
        
        MatchService.clear_future_fixtures()
        
        fixtures_created = 0
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Get available venues for the sport of the first team (assuming all teams are from the same sport)
        venues = []
        if teams and teams[0].sport_id:
            # Get active venues for this specific sport using the many-to-many relationship
            venues = MatchService.get_sport_specific_venues(teams[0].sport_id)
        
        # If no sport-specific venues found, fall back to all active venues
        if not venues:
            venues = Venue.query.filter_by(is_active=True).all()
            
        if venues:
            locations = [venue.name for venue in venues]
        
        # Shuffle teams and create bracket
        random.shuffle(teams)
        bracket = teams.copy()
        
        # Add None for byes if needed
        if len(bracket) < next_power_of_2:
            bracket.extend([None] * (next_power_of_2 - len(bracket)))
        
        current_date = start_date
        round_number = 1
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        while len(bracket) > 1:
            next_round = []
            round_matches = []
            
            for i in range(0, len(bracket), 2):
                team1 = bracket[i]
                team2 = bracket[i + 1]
                
                if team1 is None and team2 is None:
                    next_round.append(None)
                elif team1 is None:
                    next_round.append(team2)  # Bye for team2
                elif team2 is None:
                    next_round.append(team1)  # Bye for team1
                else:
                    # Select venue with least current usage for even distribution
                    location = random.choice(locations)
                    venue_id = None
                    if venues:
                        selected_venue = min(venues, key=lambda v: venue_usage[v.id])
                        location = selected_venue.name
                        venue_id = selected_venue.id
                        venue_usage[selected_venue.id] += 1
                    
                    # Create actual match
                    match = Match(
                        date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                        location=location,
                        home_team_id=team1.id,
                        away_team_id=team2.id,
                        status='scheduled',
                        stage='knockout',
                        round_number=round_number,
                        venue_id=venue_id
                    )
                    db.session.add(match)
                    fixtures_created += 1
                    round_matches.append(match)
                    
                    # Add placeholder for winner
                    next_round.append(None)  # Will be updated when match is completed
            
            bracket = next_round
            current_date += timedelta(days=match_interval_days)
            round_number += 1
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return fixtures_created

    @staticmethod
    def generate_round_robin_fixtures(team_ids: List[int], venue_ids: Optional[List[int]] = None, start_date=None, match_interval_days=1, clear_only_sport_matches=False):
        if venue_ids is None:
            venue_ids = []
        """
        Generate round-robin tournament for selected teams (max 6 teams)
        Updated to schedule matches without specific dates
        
        Args:
            team_ids: List of team IDs to include (max 6)
            venue_ids: List of venue IDs to use for matches
            start_date: Start date for fixtures (ignored)
            match_interval_days: Days between match rounds (ignored)
            clear_only_sport_matches: If True, only clear matches for the specified teams
        """
        if len(team_ids) > 6:
            raise ValueError("Round robin is limited to maximum 6 teams")
        
        if len(team_ids) < 2:
            raise ValueError("Need at least 2 teams for round robin")
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if len(teams) != len(team_ids):
            raise ValueError("Some team IDs are invalid")
        
        # Get venues if provided
        venues = []
        if venue_ids:
            from app.models import Venue
            venues = Venue.query.filter(Venue.id.in_(venue_ids), Venue.is_active == True).all()
        
        # Clear existing scheduled matches (only for these teams if specified)
        if clear_only_sport_matches:
            # Only clear matches involving these specific teams
            deleted_count = Match.query.filter(
                Match.status == 'scheduled',
                db.or_(
                    Match.home_team_id.in_(team_ids),
                    Match.away_team_id.in_(team_ids)
                )
            ).delete()
        else:
            # Clear all future matches (previous behavior)
            MatchService.clear_future_fixtures()
        
        fixtures_created = 0
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues]
        
        # Generate all possible match combinations without specific scheduling
        all_matches = []
        for i in range(len(teams)):
            for j in range(i + 1, len(teams)):
                home_team = teams[i]
                away_team = teams[j]
                all_matches.append((home_team, away_team))
        
        # Create matches without specific dates using even venue distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        for home_team, away_team in all_matches:
            # Select venue with least current usage for even distribution
            venue_id = None
            location = random.choice(locations)
            if venues:
                selected_venue = min(venues, key=lambda v: venue_usage[v.id])
                location = selected_venue.name
                venue_id = selected_venue.id
                venue_usage[selected_venue.id] += 1
            
            match = Match(
                date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                location=location,
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                status='scheduled',
                stage='round_robin',
                venue_id=venue_id
            )
            db.session.add(match)
            fixtures_created += 1
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return fixtures_created

    @staticmethod
    def clear_future_fixtures():
        """Clear all scheduled future matches"""
        deleted_count = Match.query.filter(
            Match.status == 'scheduled', 
            Match.date >= datetime.now()
        ).delete()
        db.session.commit()
        return deleted_count

    @staticmethod
    def get_upcoming_matches(limit=10):
        """Get upcoming matches"""
        return Match.query.filter(
            Match.date >= datetime.now()
        ).order_by(Match.date).limit(limit).all()

    @staticmethod
    def simulate_match_result(match_id):
        """Simulate a random result for a match"""
        match = Match.query.get_or_404(match_id)
        
        if match.status == 'completed':
            return match
        
        match.home_score = random.randint(30, 70)
        match.away_score = random.randint(30, 70)
        match.status = 'completed'
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return match

    @staticmethod
    def get_all_teams():
        """Get all teams for selection"""
        return Team.query.order_by(Team.name).all()
    
    @staticmethod
    def check_venue_availability(venue_id: int, proposed_time: datetime, match_duration_hours: float = 2.0) -> bool:
        """Check if a venue is available at the proposed time"""
        if not venue_id:
            return True  # No venue assigned, so no conflict
        
        # Get the venue to check operating hours
        venue = Venue.query.get(venue_id)
        if not venue:
            return True  # Venue doesn't exist, so no conflict check needed
        
        # Check if proposed time is within venue operating hours
        proposed_time_only = proposed_time.time()
        if proposed_time_only < venue.start_time or proposed_time_only > venue.end_time:
            return False  # Outside operating hours
        
        # Calculate end time of proposed match
        match_end_time = proposed_time + timedelta(hours=match_duration_hours)
        
        # Check for conflicts with existing matches at this venue
        # A conflict occurs if:
        # 1. The proposed match starts before an existing match ends AND
        # 2. The proposed match ends after an existing match starts
        conflicting_matches = Match.query.filter(
            Match.venue_id == venue_id,
            Match.status == 'scheduled',  # Only check scheduled matches
            Match.date < match_end_time,   # Existing match starts before proposed ends
            Match.date + timedelta(hours=match_duration_hours) > proposed_time  # Existing match ends after proposed starts
        ).all()
        
        return len(conflicting_matches) == 0  # No conflicts means venue is available
    
    @staticmethod
    def get_matches_scheduled_for_venue_on_date(venue_id: int, date: datetime) -> int:
        """Get the number of matches already scheduled for a venue on a specific date"""
        if not venue_id:
            return 0
        
        # Get the start and end of the day
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        # Count scheduled matches for this venue on this date
        match_count = Match.query.filter(
            Match.venue_id == venue_id,
            Match.status == 'scheduled',
            Match.date >= start_of_day,
            Match.date < end_of_day
        ).count()
        
        return match_count
    
    @staticmethod
    def find_next_available_slot(venue_id: int, start_date: datetime, match_duration_hours: float = 2.0) -> datetime:
        """Find the next available time slot for a match at a venue"""
        if not venue_id:
            return start_date  # No venue assigned
        
        venue = Venue.query.get(venue_id)
        if not venue:
            return start_date  # Venue doesn't exist
        
        # Start with the proposed date
        proposed_time = start_date
        
        # If proposed time is outside operating hours, move to next day at start time
        if proposed_time.time() < venue.start_time:
            proposed_time = proposed_time.replace(hour=venue.start_time.hour, minute=venue.start_time.minute)
        elif proposed_time.time() > venue.end_time:
            # Move to next day at start time
            proposed_time = (proposed_time + timedelta(days=1)).replace(
                hour=venue.start_time.hour, 
                minute=venue.start_time.minute
            )
        
        # Keep checking until we find an available slot
        max_attempts = 100  # Prevent infinite loop
        attempts = 0
        
        while attempts < max_attempts:
            # Check if we've exceeded the matches per day limit for this venue
            matches_today = MatchService.get_matches_scheduled_for_venue_on_date(venue_id, proposed_time)
            if matches_today >= venue.matches_per_day:
                # Move to next day
                proposed_time = (proposed_time + timedelta(days=1)).replace(
                    hour=venue.start_time.hour, 
                    minute=venue.start_time.minute
                )
                continue
            
            # Check if this time slot is available
            if MatchService.check_venue_availability(venue_id, proposed_time, match_duration_hours):
                return proposed_time
            
            # Move to next possible slot (2 hours later)
            proposed_time += timedelta(hours=match_duration_hours)
            
            # If we've gone past end of day, move to next day
            if proposed_time.time() > venue.end_time:
                proposed_time = (proposed_time + timedelta(days=1)).replace(
                    hour=venue.start_time.hour, 
                    minute=venue.start_time.minute
                )
            
            attempts += 1
        
        # If we couldn't find a slot, return the original proposed time
        return start_date