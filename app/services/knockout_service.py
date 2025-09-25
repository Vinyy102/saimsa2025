from datetime import datetime, timedelta
import random
import math
from .. import db
from ..models import Match, Team, Venue
from typing import Dict, List, Any, Optional, Tuple

class KnockoutService:
    @staticmethod
    def is_power_of_2(n: int) -> bool:
        """
        Check if a number is a power of 2
        """
        return n > 0 and (n & (n - 1)) == 0
    
    @staticmethod
    def create_main_bracket_from_qualified_teams(standings: dict, teams_per_group: int = 2) -> Dict[str, Any]:
        """
        Create main bracket directly from group stage standings when teams are already power of 2
        """
        # Extract qualified teams
        team_ids = []
        team_details = []
        
        for group_name, group_standings in standings.items():
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                if team_data and team_data.get('team'):
                    team_ids.append(team_data['team'].id)
                    team_details.append({
                        'team': team_data['team'],
                        'group': group_name,
                        'position': i + 1,
                        'points': team_data.get('points', 0)
                    })
        
        qualified_count = len(team_ids)
        
        # Verify it's a power of 2
        if not KnockoutService.is_power_of_2(qualified_count):
            raise ValueError(f"Expected power of 2 teams, got {qualified_count}")
        
        # Create the main bracket
        # Get active venues
        venues = Venue.query.filter_by(is_active=True).all()
        result = KnockoutService.create_main_bracket(team_ids, venues=venues)
        result['qualified_teams'] = team_details
        result['direct_creation'] = True
        
        return result

    @staticmethod
    def create_main_bracket_from_qualified_teams_for_tournament(standings: dict, teams_per_group: int, tournament_id) -> Dict[str, Any]:
        """
        Create main bracket directly from group stage standings when teams are already power of 2 for a specific tournament
        """
        # Extract qualified teams
        team_ids = []
        team_details = []
        
        for group_name, group_standings in standings.items():
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                if team_data and team_data.get('team'):
                    team_ids.append(team_data['team'].id)
                    team_details.append({
                        'team': team_data['team'],
                        'group': group_name,
                        'position': i + 1,
                        'points': team_data.get('points', 0)
                    })
        
        qualified_count = len(team_ids)
        
        # Verify it's a power of 2
        if not KnockoutService.is_power_of_2(qualified_count):
            raise ValueError(f"Expected power of 2 teams, got {qualified_count}")
        
        # Create the main bracket
        # Get active venues
        venues = Venue.query.filter_by(is_active=True).all()
        result = KnockoutService.create_main_bracket_for_tournament(team_ids, venues=venues, tournament_id=tournament_id)
        result['qualified_teams'] = team_details
        result['direct_creation'] = True
        
        return result
    
    @staticmethod
    def create_direct_knockout_bracket(team_ids: List[int], venue_ids: Optional[List[int]] = None, start_date: Optional[datetime] = None, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        if venue_ids is None:
            venue_ids = []
        """
        Create knockout bracket directly from team selection (not from group stage)
        UPDATED: For non-power-of-2 teams, create ONLY play-in matches initially.
        Main bracket created later via advance_play_in_winners_to_main_bracket() route.
        Updated to schedule matches consecutively without skipping days.
        
        Flow:
        1. If teams = power of 2: Create main bracket directly → knockout_bracket_display.html
        2. If teams ≠ power of 2: Create play-in matches only → knockout_bracket.html
           → After play-in completion → advance to main bracket → knockout_bracket_display.html
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if len(teams) != len(team_ids):
            raise ValueError("Some teams not found in database")
        
        num_teams = len(teams)
        if num_teams < 2:
            raise ValueError("At least 2 teams required for knockout tournament")
        
        # Check if matches already exist for these teams to preserve state
        existing_knockout_matches = Match.query.filter(
            Match.stage.in_(['knockout', 'main_bracket'])
        ).filter(
            Match.home_team_id.in_(team_ids) | Match.away_team_id.in_(team_ids)
        )
        if tournament_id:
            existing_knockout_matches = existing_knockout_matches.filter_by(tournament_id=tournament_id)
        existing_knockout_matches = existing_knockout_matches.all()
        
        # If matches already exist, return existing structure instead of creating new
        if existing_knockout_matches:
            # Preserve existing matches and return current state
            play_in_matches = [m for m in existing_knockout_matches if m.stage == 'knockout' and m.round_number == 0]
            main_bracket_matches = [m for m in existing_knockout_matches if m.stage == 'main_bracket' or (m.stage == 'knockout' and m.round_number > 0)]
            
            L = 2 ** math.floor(math.log2(num_teams))  # Largest power of 2 <= num_teams
            teams_to_eliminate = num_teams - L
            play_in_games = teams_to_eliminate
            has_play_in = play_in_games > 0
            
            if main_bracket_matches:
                # Main bracket already exists
                return {
                    'matches_created': len(existing_knockout_matches),
                    'tournament_info': 'Existing bracket preserved',
                    'has_play_in': has_play_in,
                    'play_in_games': play_in_games,
                    'bracket_size': L,
                    'total_teams': num_teams,
                    'existing_bracket_preserved': True
                }
            elif play_in_matches:
                # Only play-in matches exist
                return {
                    'matches_created': len(existing_knockout_matches),
                    'tournament_info': f"{len(play_in_matches)} existing play-in matches preserved",
                    'has_play_in': True,
                    'play_in_games': len(play_in_matches),
                    'bracket_size': L,
                    'total_teams': num_teams,
                    'existing_bracket_preserved': True
                }
        
        # Get venues if provided
        venues = []
        if venue_ids:
            venues = Venue.query.filter(Venue.id.in_(venue_ids), Venue.is_active == True).all()
        
        # Calculate bracket structure
        L = 2 ** math.floor(math.log2(num_teams))  # Largest power of 2 <= num_teams
        teams_to_eliminate = num_teams - L
        play_in_games = teams_to_eliminate
        
        # Shuffle teams for random seeding
        import random
        shuffled_teams = teams.copy()
        random.shuffle(shuffled_teams)
        
        matches_created = 0
        has_play_in = play_in_games > 0
        tournament_info = ""
        
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues]
        
        # Start scheduling from the specified start date and time
        current_date = start_date.replace(minute=0, second=0, microsecond=0)  # Round to nearest hour
        
        if has_play_in:
            # UPDATED: Create ONLY play-in matches initially (knockout_bracket.html phase)
            # Teams that must play to reduce number to power of 2
            play_in_teams = shuffled_teams[:teams_to_eliminate * 2]  # Teams that need to play in
            teams_with_byes = shuffled_teams[teams_to_eliminate * 2:]  # Teams with automatic advancement
            
            # Create only play-in matches (round 0) - main bracket created later via advance route
            play_in_matches = []
            for i in range(0, len(play_in_teams), 2):
                if i + 1 < len(play_in_teams):
                    play_in_matches.append((play_in_teams[i], play_in_teams[i + 1]))
            
            # Schedule play-in matches
            for i, (home_team, away_team) in enumerate(play_in_matches):
                location = random.choice(locations)
                venue_id = None
                if venues:
                    # Simple random venue assignment
                    selected_venue = random.choice(venues)
                    location = selected_venue.name
                    venue_id = selected_venue.id

                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set
                    location=location,
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    status='scheduled',
                    stage='knockout',
                    round_number=0,  # Play-in round
                    bracket_position=i,
                    match_day="Play-in Round (Pre Knockout)",
                    venue_id=venue_id,
                    tournament_id=tournament_id
                )
                db.session.add(match)
                matches_created += 1
            
            tournament_info = f"{play_in_games} play-in matches needed to reach {L}-team bracket. {len(teams_with_byes)} teams have byes."
        else:
            # Perfect power of 2 - create main bracket directly
            result = KnockoutService.create_main_bracket_for_tournament(team_ids, start_date, venues, tournament_id)
            matches_created = result['matches_created']
            tournament_info = f"Perfect {L}-team bracket (no play-in needed)"
        
        db.session.commit()
        
        return {
            'matches_created': matches_created,
            'tournament_info': tournament_info,
            'has_play_in': has_play_in,
            'play_in_games': play_in_games,
            'bracket_size': L,
            'total_teams': num_teams,
            'existing_bracket_preserved': False
        }
    
    @staticmethod
    def _create_main_bracket_structure(bracket_size: int, venues: Optional[List[Venue]] = None, position_offset: int = 0, start_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create the main bracket structure with empty team slots
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
            
        matches_created = 0
        current_date = start_date
        round_number = 1
        teams_in_round = bracket_size
        
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues]
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        if venues:
            for venue in venues:
                current_matches = Match.query.filter_by(venue_id=venue.id).count()
                venue_usage[venue.id] = current_matches
        
        while teams_in_round > 1:
            matches_in_round = teams_in_round // 2
            round_name = KnockoutService._get_round_name(teams_in_round)
            
            for i in range(matches_in_round):
                # Select venue with least current usage for even distribution
                location = random.choice(locations)
                venue_id = None
                if venues:
                    selected_venue = min(venues, key=lambda v: venue_usage[v.id])
                    location = selected_venue.name
                    venue_id = selected_venue.id
                    venue_usage[selected_venue.id] += 1
                
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set
                    location=location,
                    home_team_id=None,  # Will be filled by winners or direct assignment
                    away_team_id=None,  # Will be filled by winners or direct assignment
                    status='scheduled',
                    stage='knockout',
                    round_number=round_number,
                    bracket_position=i + position_offset,
                    match_day=round_name,
                    venue_id=venue_id
                )
                db.session.add(match)
                matches_created += 1
            
            teams_in_round //= 2
            round_number += 1
        
        return {'matches_created': matches_created}
    
    @staticmethod
    def _get_round_name(teams_in_round: int) -> str:
        """
        Get round name based on number of teams
        """
        if teams_in_round == 2:
            return "Final (Knockout Stage)"
        elif teams_in_round == 4:
            return "Semi-Finals (Knockout Stage)"
        elif teams_in_round == 8:
            return "Quarter-Finals (Knockout Stage)"
        elif teams_in_round == 16:
            return "Round of 16 (Knockout Stage)"
        else:
            return f"Round of {teams_in_round} (Knockout Stage)"

    @staticmethod
    def generate_bracket_data(teams: List[Team]) -> Dict[str, Any]:
        """
        Generate bracket data in the format expected by jQuery Bracket
        """
        # Sort teams by seed/performance if needed
        # For now, we'll just use the order provided
        
        team_names = [team.name for team in teams]
        bracket_size = 2 ** (len(team_names) - 1).bit_length()  # Next power of 2
        
        # Fill with BYEs if needed
        while len(team_names) < bracket_size:
            team_names.append(None)
        
        # Pair teams for first round
        teams_paired = []
        for i in range(0, len(team_names), 2):
            if i+1 < len(team_names):
                teams_paired.append([team_names[i] or "BYE", team_names[i+1] or "BYE"])
            else:
                teams_paired.append([team_names[i] or "BYE", "BYE"])
        
        # Initialize results structure (empty for now)
        results = [[] for _ in range(int(bracket_size/2))]
        
        return {
            "teams": teams_paired,
            "results": [results]  # Single elimination for now
        }

    @staticmethod
    def update_match_score(match_id: int, home_score: int, away_score: int) -> Match:
        """
        Update match score and handle bracket progression
        FIXED: Handle both 'knockout' and 'main_bracket' stages
        """
        match = Match.query.get_or_404(match_id)
        
        match.home_score = home_score
        match.away_score = away_score
        match.status = 'completed'
        
        # Handle bracket progression for all stages
        if match.stage == 'knockout':
            KnockoutService.advance_winner(match)
        elif match.stage == 'main_bracket':
            # Auto-advance winners for main bracket
            KnockoutService.advance_main_bracket_winners(match.tournament_id)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from ..match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return match

    @staticmethod
    def advance_winner(match: Match):
        """
        Advance the winner of a match to the next round
        """
        # Determine winner
        if match.home_score > match.away_score:
            winner_id = match.home_team_id
        elif match.away_score > match.home_score:
            winner_id = match.away_team_id
        else:
            # Handle draws (random winner for now)
            winner_id = random.choice([match.home_team_id, match.away_team_id])
        
        # Find the next match in the bracket
        next_match = Match.query.filter_by(
            stage='knockout',
            round_number=match.round_number + 1,
            bracket_position=match.bracket_position // 2  # Simple bracket progression
        ).first()
        
        if next_match:
            # Determine if this is home or away slot in next match
            if match.bracket_position % 2 == 0:
                next_match.home_team_id = winner_id
            else:
                next_match.away_team_id = winner_id
            
            # If both teams are set, mark as scheduled
            if next_match.home_team_id and next_match.away_team_id:
                next_match.status = 'scheduled'

    @staticmethod
    def simulate_match(match_id: int) -> Match:
        """
        Simulate a random result for a match
        """
        match = Match.query.get_or_404(match_id)
        
        # Generate realistic basketball scores
        home_score = random.randint(60, 110)
        away_score = random.randint(60, 110)
        
        # Ensure no ties
        while home_score == away_score:
            if random.random() > 0.5:
                home_score += 1
            else:
                away_score += 1
        
        return KnockoutService.update_match_score(match_id, home_score, away_score)

    @staticmethod
    def get_bracket_matches() -> List[Match]:
        """
        Get all knockout matches organized for bracket display
        """
        return Match.query.filter_by(stage='knockout').order_by(
            Match.round_number, Match.bracket_position
        ).all()

    @staticmethod
    def create_knockout_bracket(team_ids: List[int], start_date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Create a complete knockout bracket
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        
        # Calculate bracket size (next power of 2)
        bracket_size = 1
        while bracket_size < len(teams):
            bracket_size *= 2
        
        # Clear existing knockout matches
        Match.query.filter_by(stage='knockout').delete()
        
        # Create matches for each round
        matches_created = []
        current_date = start_date
        round_number = 1
        matches_in_round = bracket_size // 2
        
        while matches_in_round >= 1:
            for i in range(matches_in_round):
                match = Match(
                    date=current_date,
                    location="Main Arena",
                    home_team_id=None,
                    away_team_id=None,
                    status='scheduled',
                    stage='knockout',
                    round_number=round_number,
                    bracket_position=i,
                    match_day=f"Round {round_number}"
                )
                
                # For first round, assign teams
                if round_number == 1:
                    if i * 2 < len(teams):
                        match.home_team_id = teams[i * 2].id
                    if i * 2 + 1 < len(teams):
                        match.away_team_id = teams[i * 2 + 1].id
                    
                    # If both teams are set, mark as ready
                    if match.home_team_id and match.away_team_id:
                        match.status = 'scheduled'
                    else:
                        match.status = 'bye'  # One team gets a bye
                
                db.session.add(match)
                matches_created.append(match)
            
            current_date += timedelta(days=2)  # 2 days between rounds
            round_number += 1
            matches_in_round //= 2
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from ..match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return {
            'matches_created': len(matches_created),
            'bracket_size': bracket_size,
            'start_date': start_date
        }
        
    @staticmethod
    def create_main_bracket(team_ids: List[int], start_date: Optional[datetime] = None, venues: Optional[List[Venue]] = None) -> Dict[str, Any]:
        """
        Create the main bracket after power of 2 is achieved
        This replaces the old create_knockout_bracket method for main bracket
        Updated to schedule matches consecutively without skipping days
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        num_teams = len(teams)
        
        # Ensure we have a power of 2
        if num_teams & (num_teams - 1) != 0:
            raise ValueError(f"Expected power of 2 teams, got {num_teams}")
        
        # Check if main bracket already exists
        existing_main_bracket = Match.query.filter_by(stage='main_bracket').first()
        if existing_main_bracket:
            # Preserve existing bracket and return current state
            existing_matches = Match.query.filter_by(stage='main_bracket').all()
            return {
                'matches_created': len(existing_matches),
                'bracket_size': num_teams,
                'total_rounds': int(math.log2(num_teams)),
                'start_date': start_date,
                'existing_bracket_preserved': True
            }
        
        # Calculate total rounds needed (log2 of num_teams)
        total_rounds = int(math.log2(num_teams))
        
        # Clear existing main bracket matches
        Match.query.filter_by(stage='main_bracket').delete()
        
        matches_created = []
        current_date = start_date
        round_number = 1
        
        # Setup venues
        locations = ["Main Arena"]
        if venues:
            locations = [venue.name for venue in venues]
        
        # Track venue usage
        venue_schedule = {venue.id: [] for venue in venues} if venues else {}
        
        # Create ALL rounds upfront so that advance_main_bracket_winners can populate them
        teams_in_round = num_teams
        round_num = 1
        
        while teams_in_round > 1:
            matches_in_round = teams_in_round // 2
            for match_pos in range(matches_in_round):
                # Select venue/location
                location = random.choice(locations)
                venue_id = None
                if venues:
                    selected_venue = next((v for v in venues if v.name == location), None)
                    if selected_venue:
                        venue_id = selected_venue.id
                
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set
                    location=location,
                    home_team_id=None,
                    away_team_id=None,
                    status='scheduled',
                    stage='main_bracket',
                    round_number=round_num,
                    bracket_position=match_pos,
                    match_day=f"Round {round_num} (Knockout Stage)",
                    is_third_place=False,
                    venue_id=venue_id
                )
                
                # For first round, assign teams
                if round_num == 1:
                    home_team_idx = match_pos * 2
                    away_team_idx = match_pos * 2 + 1
                    
                    if home_team_idx < len(teams):
                        match.home_team_id = teams[home_team_idx].id
                    if away_team_idx < len(teams):
                        match.away_team_id = teams[away_team_idx].id
                    
                    # Both teams should be set for power of 2
                    if match.home_team_id and match.away_team_id:
                        match.status = 'scheduled'
                
                db.session.add(match)
                matches_created.append(match)
            
            teams_in_round //= 2
            round_num += 1
        
        # Create third place match if we have semifinals
        if total_rounds >= 2:
            # Select venue/location
            location = random.choice(locations)
            venue_id = None
            if venues:
                selected_venue = next((v for v in venues if v.name == location), None)
                if selected_venue:
                    venue_id = selected_venue.id
            
            third_place_match = Match(
                date=datetime.min,  # Use minimum datetime to indicate no time set
                location=location,
                home_team_id=None,  # Set to None initially
                away_team_id=None,  # Set to None initially
                status='scheduled',
                stage='main_bracket',
                round_number=total_rounds,  # Same round as final
                bracket_position=999,  # Special position for third place
                match_day=f"Third Place (Knockout Stage)",
                is_third_place=True,
                venue_id=venue_id
            )
            db.session.add(third_place_match)
            matches_created.append(third_place_match)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from ..match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return {
            'matches_created': len(matches_created),
            'bracket_size': num_teams,
            'total_rounds': total_rounds,
            'start_date': start_date,
            'existing_bracket_preserved': False
        }
    
    @staticmethod
    def create_main_bracket_for_tournament(team_ids: List[int], start_date: Optional[datetime] = None, venues: Optional[List[Venue]] = None, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Create the main bracket after power of 2 is achieved for a specific tournament
        This replaces the old create_knockout_bracket method for main bracket
        Updated to schedule matches consecutively without skipping days
        """
        if start_date is None:
            start_date = datetime.now() + timedelta(days=1)
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        num_teams = len(teams)
        
        # Ensure we have a power of 2
        if num_teams & (num_teams - 1) != 0:
            raise ValueError(f"Expected power of 2 teams, got {num_teams}")
        
        # Check if main bracket already exists for this tournament
        existing_main_bracket = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).first()
        if existing_main_bracket:
            # Preserve existing bracket and return current state
            existing_matches = Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).all()
            return {
                'matches_created': len(existing_matches),
                'bracket_size': num_teams,
                'total_rounds': int(math.log2(num_teams)),
                'start_date': start_date,
                'existing_bracket_preserved': True
            }
        
        # Calculate total rounds needed (log2 of num_teams)
        total_rounds = int(math.log2(num_teams))
        
        # Clear existing main bracket matches for this tournament
        Match.query.filter_by(stage='main_bracket', tournament_id=tournament_id).delete()
        
        matches_created = []
        current_date = start_date
        round_number = 1
        
        # Setup venues
        locations = ["Main Arena"]
        if venues:
            locations = [venue.name for venue in venues]
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        if venues:
            for venue in venues:
                current_matches = Match.query.filter_by(venue_id=venue.id).count()
                venue_usage[venue.id] = current_matches
        
        # Create ALL rounds upfront so that advance_main_bracket_winners can populate them
        teams_in_round = num_teams
        round_num = 1
        
        while teams_in_round > 1:
            matches_in_round = teams_in_round // 2
            for match_pos in range(matches_in_round):
                # Select venue with least current usage for even distribution
                location = random.choice(locations)
                venue_id = None
                if venues:
                    selected_venue = min(venues, key=lambda v: venue_usage.get(v.id, 0))
                    location = selected_venue.name
                    venue_id = selected_venue.id
                    venue_usage[selected_venue.id] = venue_usage.get(selected_venue.id, 0) + 1
                
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set
                    location=location,
                    home_team_id=None,
                    away_team_id=None,
                    status='scheduled',
                    stage='main_bracket',
                    round_number=round_num,
                    bracket_position=match_pos,
                    match_day=f"Round {round_num} (Knockout Stage)",
                    is_third_place=False,
                    venue_id=venue_id,
                    tournament_id=tournament_id
                )
                
                # For first round, assign teams
                if round_num == 1:
                    home_team_idx = match_pos * 2
                    away_team_idx = match_pos * 2 + 1
                    
                    if home_team_idx < len(teams):
                        match.home_team_id = teams[home_team_idx].id
                    if away_team_idx < len(teams):
                        match.away_team_id = teams[away_team_idx].id
                    
                    # Both teams should be set for power of 2
                    if match.home_team_id and match.away_team_id:
                        match.status = 'scheduled'
                
                db.session.add(match)
                matches_created.append(match)
            
            teams_in_round //= 2
            round_num += 1
        
        # Create third place match if we have semifinals
        if total_rounds >= 2:
            # Select venue/location
            location = random.choice(locations)
            venue_id = None
            if venues:
                selected_venue = min(venues, key=lambda v: venue_usage.get(v.id, 0))
                location = selected_venue.name
                venue_id = selected_venue.id
            
            third_place_match = Match(
                date=datetime.min,
                location=location,
                home_team_id=None,  # Set to None initially
                away_team_id=None,  # Set to None initially
                status='scheduled',
                stage='main_bracket',
                round_number=total_rounds,  # Same round as final
                bracket_position=999,  # Special position for third place
                match_day=f"Third Place (Knockout Stage)",
                is_third_place=True,
                venue_id=venue_id,
                tournament_id=tournament_id
            )
            db.session.add(third_place_match)
            matches_created.append(third_place_match)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from ..match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return {
            'matches_created': len(matches_created),
            'bracket_size': num_teams,
            'total_rounds': total_rounds,
            'start_date': start_date,
            'existing_bracket_preserved': False
        }
        
    @staticmethod
    def advance_main_bracket_winners(tournament_id=None):
        """
        Advance winners in the main bracket to next round
        FIXED: Proper bracket positioning and validation to prevent integrity errors
        FIXED: Don't change status of completed matches
        ENHANCED: Create next round matches when current round is complete
        """
        # Find completed matches that haven't had their winners advanced
        query = Match.query.filter_by(
            stage='main_bracket',
            status='completed'
        )
        
        # Filter by tournament if specified
        if tournament_id:
            query = query.filter_by(tournament_id=tournament_id)
            
        completed_matches = query.all()
        
        winners_advanced = 0
        
        for match in completed_matches:
            if match.is_third_place:
                continue  # Third place match doesn't advance
            
            # Determine winner and loser
            if match.home_score > match.away_score:
                winner_id = match.home_team_id
                loser_id = match.away_team_id
            elif match.away_score > match.home_score:
                winner_id = match.away_team_id
                loser_id = match.home_team_id
            else:
                # Handle draws (use home team advantage)
                winner_id = match.home_team_id
                loser_id = match.away_team_id
            
            # Ensure bracket_position is an integer
            try:
                bracket_position = int(match.bracket_position) if match.bracket_position is not None else 0
            except (ValueError, TypeError):
                bracket_position = 0
            
            # Find next round match for this winner
            next_round = match.round_number + 1
            next_match_position = bracket_position // 2
            
            # Use raw SQL to handle type casting for bracket_position
            from sqlalchemy import text
            next_match = Match.query.filter(
                Match.stage == 'main_bracket',
                Match.round_number == next_round,
                Match.bracket_position.cast(db.Integer) == next_match_position,
                Match.is_third_place == False
            ).first()
            
            if next_match:
                # FIXED: Ensure we don't assign same team to both positions
                if bracket_position % 2 == 0:  # Even position goes to home
                    if next_match.home_team_id is None and next_match.away_team_id != winner_id:
                        next_match.home_team_id = winner_id
                        winners_advanced += 1
                else:  # Odd position goes to away
                    if next_match.away_team_id is None and next_match.home_team_id != winner_id:
                        next_match.away_team_id = winner_id
                        winners_advanced += 1
                
                # FIXED: Only update NEXT match status, not current match
                if (next_match.home_team_id and next_match.away_team_id and 
                    next_match.home_team_id != next_match.away_team_id and
                    next_match.status != 'completed'):  # Don't override completed matches
                    next_match.status = 'scheduled'
            
            # Handle third place match (semi-final losers only)
            if match.round_number == KnockoutService._get_semifinal_round(tournament_id):
                # Find the third place match
                third_place_match_query = Match.query.filter_by(
                    stage='main_bracket',
                    is_third_place=True
                )
                if tournament_id:
                    third_place_match_query = third_place_match_query.filter_by(tournament_id=tournament_id)
                third_place_match = third_place_match_query.first()
                
                if third_place_match:
                    # Assign loser to third place match with constraint validation
                    # Additional check to ensure we're not assigning the same team to both positions
                    if (third_place_match.home_team_id is None and 
                        third_place_match.away_team_id != loser_id):
                        third_place_match.home_team_id = loser_id
                    elif (third_place_match.away_team_id is None and 
                          third_place_match.home_team_id != loser_id):
                        third_place_match.away_team_id = loser_id
                    
                    # If both teams are set and different, mark as scheduled
                    if (third_place_match.home_team_id and third_place_match.away_team_id and 
                        third_place_match.home_team_id != third_place_match.away_team_id):
                        third_place_match.status = 'scheduled'
        
        # ENHANCED: Check if current round is complete and create next round matches
        if tournament_id:
            # Group matches by round
            rounds = {}
            all_main_matches_query = Match.query.filter_by(
                stage='main_bracket',
                tournament_id=tournament_id
            )
            all_main_matches = all_main_matches_query.all()
            
            for m in all_main_matches:
                if m.round_number not in rounds:
                    rounds[m.round_number] = []
                rounds[m.round_number].append(m)
            
            # Check each round to see if it's complete and create next round if needed
            for round_num in sorted(rounds.keys()):
                round_matches = rounds[round_num]
                
                # Check if all matches in this round are completed (excluding third place)
                main_round_matches = [m for m in round_matches if not m.is_third_place]
                all_completed = all(m.status == 'completed' for m in main_round_matches) and len(main_round_matches) > 0
                
                if all_completed and main_round_matches:
                    # Check if next round exists
                    next_round_num = round_num + 1
                    next_round_exists = any(
                        m.round_number == next_round_num and not m.is_third_place 
                        for m in all_main_matches
                    )
                    
                    # If next round doesn't exist and we're not at the final, create it
                    if not next_round_exists and next_round_num <= KnockoutService._get_final_round(tournament_id):
                        # Create next round matches
                        KnockoutService._create_next_round_matches(round_num, tournament_id)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from ..match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return winners_advanced

    @staticmethod
    def _get_semifinal_round(tournament_id=None) -> int:
        """
        Get the round number for semifinals in current main bracket
        """
        query = db.session.query(db.func.max(Match.round_number)).filter_by(
            stage='main_bracket',
            is_third_place=False
        )
        if tournament_id:
            query = query.filter_by(tournament_id=tournament_id)
        max_round = query.scalar()
        
        return max_round - 1 if max_round and max_round > 1 else 0
    
    @staticmethod
    def _get_final_round(tournament_id=None) -> int:
        """
        Get the round number for final in current main bracket
        """
        query = db.session.query(db.func.max(Match.round_number)).filter_by(
            stage='main_bracket',
            is_third_place=False
        )
        if tournament_id:
            query = query.filter_by(tournament_id=tournament_id)
        max_round = query.scalar()
        
        return max_round if max_round else 0

    @staticmethod
    def _create_next_round_matches(current_round_num, tournament_id):
        """
        Create matches for the next round based on current round winners
        """
        from datetime import datetime
        from ..models import Match, Venue
        
        # Get current round matches
        current_round_matches = Match.query.filter_by(
            stage='main_bracket',
            round_number=current_round_num,
            tournament_id=tournament_id,
            is_third_place=False
        ).all()
        
        if not current_round_matches:
            return
        
        # Get winners from current round
        winners = []
        for match in current_round_matches:
            if match.status == 'completed':
                if match.home_score > match.away_score:
                    winners.append(match.home_team_id)
                elif match.away_score > match.home_score:
                    winners.append(match.away_team_id)
                else:
                    # Handle draws (use home team advantage)
                    winners.append(match.home_team_id)
        
        if len(winners) < 2:
            return  # Need at least 2 teams for a match
        
        # Create next round matches
        next_round_num = current_round_num + 1
        matches_to_create = len(winners) // 2
        
        # Get venues for this tournament
        tournament_matches = Match.query.filter_by(tournament_id=tournament_id).all()
        venue_ids = list(set(m.venue_id for m in tournament_matches if m.venue_id))
        venues = Venue.query.filter(Venue.id.in_(venue_ids)).all() if venue_ids else []
        locations = [venue.name for venue in venues] if venues else ["Main Arena"]
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues or []:
            if venue is not None:
                current_matches = Match.query.filter_by(venue_id=venue.id).count()
                venue_usage[venue.id] = current_matches
        
        created_matches = []
        
        for i in range(matches_to_create):
            # Select venue with least current usage for even distribution
            location = locations[0] if locations else "Main Arena"
            venue_id = None
            if venues:
                selected_venue = min(venues, key=lambda v: venue_usage.get(v.id, 0))
                location = selected_venue.name
                venue_id = selected_venue.id
                venue_usage[selected_venue.id] = venue_usage.get(selected_venue.id, 0) + 1
            
            home_team_id = winners[i * 2] if i * 2 < len(winners) else None
            away_team_id = winners[i * 2 + 1] if i * 2 + 1 < len(winners) else None
            
            match = Match(
                date=datetime.min,  # Will be scheduled later
                location=location,
                home_team_id=home_team_id,
                away_team_id=away_team_id,
                status='scheduled' if home_team_id and away_team_id else 'scheduled',
                stage='main_bracket',
                round_number=next_round_num,
                bracket_position=i,
                match_day=f"Round {next_round_num} (Knockout Stage)",
                is_third_place=False,
                venue_id=venue_id,
                tournament_id=tournament_id
            )
            
            db.session.add(match)
            created_matches.append(match)
        
        # Create third place match if this is the semifinal round
        if len(winners) == 4:  # Semifinals have 4 teams
            location = locations[0] if locations else "Main Arena"
            venue_id = None
            if venues:
                selected_venue = min(venues, key=lambda v: venue_usage.get(v.id, 0))
                location = selected_venue.name
                venue_id = selected_venue.id
            
            third_place_match = Match(
                date=datetime.min,
                location=location,
                home_team_id=None,
                away_team_id=None,
                status='scheduled',
                stage='main_bracket',
                round_number=next_round_num,
                bracket_position=999,
                match_day=f"Third Place (Knockout Stage)",
                is_third_place=True,
                venue_id=venue_id,
                tournament_id=tournament_id
            )
            db.session.add(third_place_match)
            created_matches.append(third_place_match)
        
        db.session.commit()
        return created_matches
    
    @staticmethod
    def get_bracket_progress(matches: List[Match]) -> Dict[str, Any]:
        """
        Get current progress of the main bracket
        """
        if not matches:
            return {
                'total_matches': 0,
                'completed_matches': 0,
                'current_round': 0,
                'tournament_complete': False,
                'can_advance': False
            }
        
        total_matches = len([m for m in matches if not m.is_third_place])
        completed_matches = len([m for m in matches if m.status == 'completed' and not m.is_third_place])
        
        # Find current round
        current_round = 0
        for match in matches:
            if match.status == 'scheduled' and match.home_team_id and match.away_team_id:
                current_round = max(current_round, match.round_number)
        
        # Check if tournament is complete (final match completed AND all matches completed)
        final_round = max([m.round_number for m in matches if not m.is_third_place]) if matches else 0
        final_match = next((m for m in matches if m.round_number == final_round and not m.is_third_place), None)
        tournament_complete = False
        
        # Tournament is complete only if final match is completed AND all matches are completed
        if final_match and final_match.status == 'completed':
            # Check if all non-third place matches are completed
            all_matches_completed = len([m for m in matches if not m.is_third_place]) == completed_matches
            if all_matches_completed:
                tournament_complete = True
        
        # Check if we can advance winners
        can_advance = any(m.status == 'completed' for m in matches if not m.is_third_place)
        
        # Ensure final_round is properly handled
        final_round = final_round if final_round is not None else 0
        
        return {
            'total_matches': total_matches,
            'completed_matches': completed_matches,
            'current_round': current_round,
            'final_round': final_round,
            'tournament_complete': tournament_complete,
            'can_advance': can_advance
        }
    
    @staticmethod
    def get_champion(matches: List[Match]) -> Dict[str, Any]:
        """
        Get tournament champion and runner-up from main bracket
        """
        if not matches:
            return {'champion': None, 'runner_up': None, 'third_place': None}
        
        # Find final match
        final_round = max([m.round_number for m in matches if not m.is_third_place]) if matches else 0
        final_match = next((m for m in matches if m.round_number == final_round and not m.is_third_place), None)
        
        champion = None
        runner_up = None
        
        if final_match and final_match.status == 'completed':
            if (final_match.home_team and final_match.away_team and 
                final_match.home_score is not None and final_match.away_score is not None and
                final_match.home_score > final_match.away_score):
                champion = final_match.home_team
                runner_up = final_match.away_team
            elif (final_match.home_team and final_match.away_team and 
                  final_match.home_score is not None and final_match.away_score is not None and
                  final_match.away_score > final_match.home_score):
                champion = final_match.away_team
                runner_up = final_match.home_team
        
        # Find third place
        third_place = None
        third_place_match = next((m for m in matches if m.is_third_place), None)
        if (third_place_match and third_place_match.status == 'completed' and 
            third_place_match.home_team and third_place_match.away_team and
            third_place_match.home_score is not None and third_place_match.away_score is not None):
            if third_place_match.home_score > third_place_match.away_score:
                third_place = third_place_match.home_team
            elif third_place_match.away_score > third_place_match.home_score:
                third_place = third_place_match.away_team
        
        # Ensure all values are properly handled before returning
        return {
            'champion': champion if champion is not None else None,
            'runner_up': runner_up if runner_up is not None else None,
            'third_place': third_place if third_place is not None else None
        }
    
    @staticmethod
    def simulate_all_main_bracket_matches() -> Dict[str, Any]:
        """
        Simulate all remaining main bracket matches
        """
        remaining_matches = Match.query.filter_by(
            stage='main_bracket',
            status='scheduled'
        ).filter(
            Match.home_team_id.isnot(None),
            Match.away_team_id.isnot(None)
        ).all()
        
        matches_simulated = 0
        for match in remaining_matches:
            try:
                KnockoutService.simulate_match(match.id)
                matches_simulated += 1
                
                # Advance winners after each match
                KnockoutService.advance_main_bracket_winners(match.tournament_id)
                
            except Exception as e:
                continue  # Skip problematic matches
        
        # Get final tournament status
        all_matches = Match.query.filter_by(stage='main_bracket').all()
        progress = KnockoutService.get_bracket_progress(all_matches)
        champion = KnockoutService.get_champion(all_matches)
        
        return {
            'matches_simulated': matches_simulated,
            'tournament_complete': progress['tournament_complete'],
            'champion': champion['champion']
        }

    @staticmethod
    def advance_play_in_winners_to_main_bracket() -> Dict[str, Any]:
        """
        NEW METHOD: Advance play-in winners to main bracket after all play-in matches complete
        This creates the main bracket phase after power of 2 is achieved
        """
        # Check if all play-in matches are completed
        play_in_matches = Match.query.filter_by(stage='knockout', round_number=0).all()
        
        if not play_in_matches:
            raise ValueError("No play-in matches found")
        
        incomplete_play_in = [m for m in play_in_matches if m.status != 'completed']
        if incomplete_play_in:
            raise ValueError(f"{len(incomplete_play_in)} play-in matches are still incomplete")
        
        # Check if main bracket already exists
        main_bracket_matches = Match.query.filter_by(stage='main_bracket').all()
        if main_bracket_matches:
            raise ValueError("Main bracket already exists")
        
        # Get play-in winners
        winners = []
        for match in play_in_matches:
            if match.home_score > match.away_score:
                winner_id = match.home_team_id
            elif match.away_score > match.home_score:
                winner_id = match.away_team_id
            else:
                # Handle draws with random winner
                winner_id = random.choice([match.home_team_id, match.away_team_id])
            winners.append(winner_id)
        
        # Get teams with byes (from group stage standings)
        # This is a simplified approach - get teams that qualified but weren't in play-in
        from ..group_stage_service import GroupStageService
        
        try:
            # Try to get proper qualified teams data
            qualified_teams_data = GroupStageService.validate_qualified_teams()
            all_qualified_team_ids = [team.id for team in qualified_teams_data]
            
            # Teams in play-in
            play_in_team_ids = set()
            for match in play_in_matches:
                play_in_team_ids.add(match.home_team_id)
                play_in_team_ids.add(match.away_team_id)
            
            # Teams with byes (qualified but not in play-in)
            bye_team_ids = [tid for tid in all_qualified_team_ids if tid not in play_in_team_ids]
            
            # Combine play-in winners with bye teams
            all_bracket_teams = winners + bye_team_ids
            
        except:
            # Fallback: just use play-in winners
            all_bracket_teams = winners
        
        # Ensure it's a power of 2
        if not KnockoutService.is_power_of_2(len(all_bracket_teams)):
            raise ValueError(f"Expected power of 2 teams for main bracket, got {len(all_bracket_teams)}")
        
        # Create main bracket
        result = KnockoutService.create_main_bracket(all_bracket_teams)
        
        return {
            'winners_advanced': len(winners),
            'main_bracket_created': True,
            'main_bracket_matches': result['matches_created'],
            'total_teams': len(all_bracket_teams)
        }
    
    @staticmethod
    def get_remaining_teams_after_direct_play_in() -> Dict[str, Any]:
        """
        Get remaining teams data for direct knockout tournaments (not from group stages)
        This creates a simplified version of remaining teams data for display
        """
        # Get all completed play-in matches
        play_in_matches = Match.query.filter_by(
            stage='knockout', 
            round_number=0, 
            status='completed'
        ).all()
        
        if not play_in_matches:
            return {
                'remaining_teams': [],
                'total_remaining': 0,
                'teams_with_byes': 0,
                'play_in_winners': 0,
                'power_of_2_achieved': False
            }
        
        # Get play-in winners
        play_in_winners = []
        for match in play_in_matches:
            if match.home_score > match.away_score:
                winner = match.home_team
            elif match.away_score > match.home_score:
                winner = match.away_team
            else:
                # Handle draws with random winner
                winner = random.choice([match.home_team, match.away_team])
            
            play_in_winners.append({
                'team': winner,
                'seed': len(play_in_winners) + 1,
                'points': 0,  # No group stage points for direct knockout
                'goal_difference': 0,
                'goals_for': 0,
                'source': 'Play-in Winner'
            })
        
        # Get teams that weren't in play-in (bye teams)
        # Find all teams that participated in knockout but weren't in play-in
        all_knockout_teams = set()
        play_in_team_ids = set()
        
        for match in play_in_matches:
            play_in_team_ids.add(match.home_team_id)
            play_in_team_ids.add(match.away_team_id)
        
        # Get all teams from any knockout matches to find bye teams
        all_knockout_matches = Match.query.filter_by(stage='knockout').all()
        for match in all_knockout_matches:
            if match.home_team_id:
                all_knockout_teams.add(match.home_team_id)
            if match.away_team_id:
                all_knockout_teams.add(match.away_team_id)
        
        # Teams with byes are those in knockout but not in play-in
        bye_team_ids = all_knockout_teams - play_in_team_ids
        bye_teams = []
        
        for team_id in bye_team_ids:
            team = Team.query.get(team_id)
            if team:
                bye_teams.append({
                    'team': team,
                    'seed': len(bye_teams) + 1,
                    'points': 0,  # No group stage points for direct knockout
                    'goal_difference': 0,
                    'goals_for': 0,
                    'source': 'Bye'
                })
        
        # Combine all teams
        remaining_teams = bye_teams + play_in_winners
        total_remaining = len(remaining_teams)
        
        return {
            'remaining_teams': remaining_teams,
            'total_remaining': total_remaining,
            'teams_with_byes': len(bye_teams),
            'play_in_winners': len(play_in_winners),
            'power_of_2_achieved': KnockoutService.is_power_of_2(total_remaining)
        }
    
    @staticmethod
    def get_all_knockout_teams() -> Dict[str, Any]:
        """
        Get all teams involved in the knockout tournament regardless of how it was generated
        This provides a comprehensive list for display in the knockout_bracket.html template
        """
        # Get all knockout matches (both stage='knockout' and stage='main_bracket')
        knockout_matches = Match.query.filter(
            Match.stage.in_(['knockout', 'main_bracket'])
        ).all()
        
        if not knockout_matches:
            return {
                'teams': [],
                'total_teams': 0,
                'play_in_teams': [],
                'main_bracket_teams': [],
                'eliminated_teams': [],
                'remaining_teams': [],
                'tournament_structure': 'No knockout matches found'
            }
        
        # Collect all unique team IDs from knockout matches
        all_team_ids = set()
        play_in_team_ids = set()
        main_bracket_team_ids = set()
        
        for match in knockout_matches:
            if match.home_team_id:
                all_team_ids.add(match.home_team_id)
                if match.stage == 'knockout' and match.round_number == 0:
                    play_in_team_ids.add(match.home_team_id)
                elif match.stage == 'main_bracket' or (match.stage == 'knockout' and match.round_number > 0):
                    main_bracket_team_ids.add(match.home_team_id)
            
            if match.away_team_id:
                all_team_ids.add(match.away_team_id)
                if match.stage == 'knockout' and match.round_number == 0:
                    play_in_team_ids.add(match.away_team_id)
                elif match.stage == 'main_bracket' or (match.stage == 'knockout' and match.round_number > 0):
                    main_bracket_team_ids.add(match.away_team_id)
        
        # Get team objects
        all_teams = Team.query.filter(Team.id.in_(all_team_ids)).all()
        team_dict = {team.id: team for team in all_teams}
        
        # Track eliminated teams from completed matches
        eliminated_team_ids = set()
        remaining_team_ids = all_team_ids.copy()
        
        completed_matches = [m for m in knockout_matches if m.status == 'completed']
        for match in completed_matches:
            if match.home_team_id and match.away_team_id:
                # Determine loser
                if match.home_score > match.away_score:
                    eliminated_team_ids.add(match.away_team_id)
                    remaining_team_ids.discard(match.away_team_id)
                elif match.away_score > match.home_score:
                    eliminated_team_ids.add(match.home_team_id)
                    remaining_team_ids.discard(match.home_team_id)
                # For draws, we don't eliminate anyone until determined by penalties/rules
        
        # Create team data lists
        play_in_teams = [{
            'team': team_dict[team_id],
            'status': 'eliminated' if team_id in eliminated_team_ids else 'active',
            'category': 'Play-in'
        } for team_id in play_in_team_ids if team_id in team_dict]
        
        main_bracket_teams = [{
            'team': team_dict[team_id],
            'status': 'eliminated' if team_id in eliminated_team_ids else 'active',
            'category': 'Main Bracket'
        } for team_id in main_bracket_team_ids if team_id in team_dict]
        
        eliminated_teams = [{
            'team': team_dict[team_id],
            'status': 'eliminated',
            'category': 'Play-in' if team_id in play_in_team_ids else 'Main Bracket'
        } for team_id in eliminated_team_ids if team_id in team_dict]
        
        remaining_teams = [{
            'team': team_dict[team_id],
            'status': 'active',
            'category': 'Play-in' if team_id in play_in_team_ids else 'Main Bracket'
        } for team_id in remaining_team_ids if team_id in team_dict]
        
        # All teams with status
        all_teams_with_status = [{
            'team': team_dict[team_id],
            'status': 'eliminated' if team_id in eliminated_team_ids else 'active',
            'category': 'Play-in' if team_id in play_in_team_ids else 'Main Bracket'
        } for team_id in all_team_ids if team_id in team_dict]
        
        # Sort teams by name for consistent display
        all_teams_with_status.sort(key=lambda x: x['team'].name)
        play_in_teams.sort(key=lambda x: x['team'].name)
        main_bracket_teams.sort(key=lambda x: x['team'].name)
        eliminated_teams.sort(key=lambda x: x['team'].name)
        remaining_teams.sort(key=lambda x: x['team'].name)
        
        # Determine tournament structure
        has_play_in = len(play_in_team_ids) > 0
        has_main_bracket = len(main_bracket_team_ids) > 0
        
        if has_play_in and has_main_bracket:
            tournament_structure = f"Play-in + Main Bracket ({len(play_in_team_ids)} play-in, {len(main_bracket_team_ids)} main bracket)"
        elif has_play_in:
            tournament_structure = f"Play-in Only ({len(play_in_team_ids)} teams)"
        elif has_main_bracket:
            tournament_structure = f"Main Bracket Only ({len(main_bracket_team_ids)} teams)"
        else:
            tournament_structure = "Unknown structure"
        
        return {
            'teams': all_teams_with_status,
            'total_teams': len(all_teams_with_status),
            'play_in_teams': play_in_teams,
            'main_bracket_teams': main_bracket_teams,
            'eliminated_teams': eliminated_teams,
            'remaining_teams': remaining_teams,
            'tournament_structure': tournament_structure,
            'has_play_in': has_play_in,
            'has_main_bracket': has_main_bracket,
            'elimination_count': len(eliminated_team_ids),
            'active_count': len(remaining_team_ids)
        }
