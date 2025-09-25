from datetime import datetime, timedelta
import random
import math
from typing import List, Dict, Any, Tuple, Optional
from app import db
from app.models import Match, Team, Venue, Tournament
from .scheduling_service import SchedulingService


class GroupStageService:
    @staticmethod
    def _serialize_team(team):
        """Serialize a Team object to a dictionary."""
        if not team:
            return None
        return {
            'id': team.id,
            'name': team.name,
            'coach': team.coach,
            'sport_id': team.sport_id,
            'country': team.country,
            'municipality': team.municipality,
            'created_at': team.created_at.isoformat() if team.created_at else None
        }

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
            matches_today = GroupStageService.get_matches_scheduled_for_venue_on_date(venue_id, proposed_time)
            if matches_today >= venue.matches_per_day:
                # Move to next day
                proposed_time = (proposed_time + timedelta(days=1)).replace(
                    hour=venue.start_time.hour, 
                    minute=venue.start_time.minute
                )
                continue
            
            # Check if this time slot is available
            if GroupStageService.check_venue_availability(venue_id, proposed_time, match_duration_hours):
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
        
        # If we can't find a slot, return the original time
        return start_date
    
    @staticmethod
    def _calculate_mixed_groups(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate mixed group structure with preference for 7-team groups and 4-team groups as fallback.
        """
        # Calculate how many 7-team groups we can create
        seven_team_groups = total_teams // 7
        remainder = total_teams % 7
        
        # If we can create at least one 7-team group
        if seven_team_groups > 0:
            group_sizes = [7] * seven_team_groups
            
            # Handle remainder
            if remainder > 0:
                if remainder >= 4:
                    # Add one more group with the remainder if it's 4 or more
                    group_sizes.append(remainder)
                else:
                    # If remainder is less than 4, add to last 7-team group
                    group_sizes[-1] += remainder
            
            return len(group_sizes), group_sizes
        else:
            # Special case: if we can't make groups of 7, use the frontend-compatible approach
            # For small teams, just create one group with all teams
            if total_teams < 7:
                return 1, [total_teams]
            # For teams that are multiples of 4: create groups of 4
            elif total_teams % 4 == 0:
                num_groups = total_teams // 4
                return num_groups, [4] * num_groups
            # For teams that are multiples of 3: create groups of 3
            elif total_teams % 3 == 0:
                num_groups = total_teams // 3
                return num_groups, [3] * num_groups
            else:
                # For other cases, find the optimal mix of 3s and 4s
                max_groups_of_4 = total_teams // 4
                remainder = total_teams % 4
                
                if remainder == 0:
                    num_groups = total_teams // 4
                    return num_groups, [4] * num_groups
                elif remainder == 1:
                    # Convert one group of 4 to a group of 3, then we have remainder of 2
                    num_groups_of_4 = max_groups_of_4 - 1
                    num_groups_of_3 = (total_teams - num_groups_of_4 * 4) // 3
                    num_groups = num_groups_of_4 + num_groups_of_3
                    group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
                    return num_groups, group_sizes
                elif remainder == 2:
                    # Need to convert two groups of 4 to groups of 3
                    if max_groups_of_4 >= 2:
                        num_groups_of_4 = max_groups_of_4 - 2
                        num_groups_of_3 = (total_teams - num_groups_of_4 * 4) // 3
                        num_groups = num_groups_of_4 + num_groups_of_3
                        group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
                        return num_groups, group_sizes
                    else:
                        # Not enough groups of 4 to convert, use all groups of 3
                        num_groups = total_teams // 3
                        return num_groups, [3] * num_groups
                else:  # remainder == 3
                    num_groups_of_4 = max_groups_of_4
                    num_groups_of_3 = 1
                    num_groups = num_groups_of_4 + num_groups_of_3
                    group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
                    return num_groups, group_sizes

    @staticmethod
    def _calculate_groups_for_soccer(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for soccer with new rules:
        Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_netball(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for netball with new rules:
        Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def calculate_group_structure(total_teams: int, sport_code: Optional[str] = None) -> Tuple[int, List[int]]:
        """
        Calculate optimal group structure based on number of teams
        New implementation: Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        if total_teams < 1:
            raise ValueError("At least 1 team required for group stage tournament")
        
        # Determine number of groups based on team count
        if total_teams <= 7:
            num_groups = 1
        elif total_teams <= 15:
            num_groups = 2
        elif total_teams <= 32:
            num_groups = 4
        else:
            num_groups = 8
        
        # Calculate how many teams per group, distributing as evenly as possible
        base_teams_per_group = total_teams // num_groups
        remainder = total_teams % num_groups
        
        # Create group sizes - distribute remainder teams across first groups
        group_sizes = []
        for i in range(num_groups):
            if i < remainder:
                group_sizes.append(base_teams_per_group + 1)
            else:
                group_sizes.append(base_teams_per_group)
        
        # Ensure no group has more than 8 teams
        if max(group_sizes) > 8:
            raise ValueError("Cannot create groups with more than 8 teams")
        
        return num_groups, group_sizes

    @staticmethod
    def _calculate_groups_for_snooker(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for snooker with new rules:
        Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_snooker_50_teams() -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for snooker with exactly 50 teams
        with new rules: 4 groups with max 8 teams per group
        """
        # For snooker with 50 teams, create 4 groups (16-13 teams per group)
        num_groups = 4
        total_teams = 50
        
        # Calculate how many teams per group, distributing as evenly as possible
        base_teams_per_group = total_teams // num_groups
        remainder = total_teams % num_groups
        
        # Create group sizes - distribute remainder teams across first groups
        group_sizes = []
        for i in range(num_groups):
            if i < remainder:
                group_sizes.append(base_teams_per_group + 1)
            else:
                group_sizes.append(base_teams_per_group)
        
        return num_groups, group_sizes

    @staticmethod
    def _calculate_groups_for_snooker_doubles_50_teams() -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for snooker doubles with exactly 50 teams
        with new rules: 4 groups with max 8 teams per group
        """
        # For snooker doubles with 50 teams, create 4 groups (16-13 teams per group)
        num_groups = 4
        total_teams = 50
        
        # Calculate how many teams per group, distributing as evenly as possible
        base_teams_per_group = total_teams // num_groups
        remainder = total_teams % num_groups
        
        # Create group sizes - distribute remainder teams across first groups
        group_sizes = []
        for i in range(num_groups):
            if i < remainder:
                group_sizes.append(base_teams_per_group + 1)
            else:
                group_sizes.append(base_teams_per_group)
        
        return num_groups, group_sizes

    @staticmethod
    def _calculate_groups_for_single_group(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for chess and ring board
        with exactly 1 group (round-robin tournament).
        """
        # For these sports, always create exactly 1 group
        num_groups = 1
        
        # All teams go in the single group
        group_sizes = [total_teams]
        
        # Ensure no group has more than 8 teams
        if max(group_sizes) > 8:
            raise ValueError("Cannot create groups with more than 8 teams for this sport")
        
        return num_groups, group_sizes

    @staticmethod
    def _calculate_groups_for_four_groups_max_eight(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for volleyball, darts, and table tennis variations
        with new rules: Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_two_groups_max_eight(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for morabaraba and lawn tennis variations
        with new rules: Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_soccer_40_plus(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for soccer with 40+ teams
        with new rules: Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_netball_40_plus(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for netball with 40+ teams
        with new rules: Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_snooker_doubles(total_teams: int) -> Tuple[int, List[int]]:
        """
        Calculate group structure specifically for snooker doubles with new rules:
        Only allow groups of 1, 2, 4, or 8 with max 8 teams per group
        Rules:
        - 7 or fewer teams → 1 group
        - 8 to 15 teams → 2 groups
        - 16 to 32 teams → 4 groups
        - Above 32 teams → 8 groups
        """
        return GroupStageService.calculate_group_structure(total_teams)

    @staticmethod
    def _calculate_groups_for_specific_sports(total_teams: int) -> Tuple[int, List[int]]:
        """
        DEPRECATED: This method is no longer used. Use specific methods for each sport instead:
        - _calculate_groups_for_netball
        - _calculate_groups_for_snooker
        - _calculate_groups_for_snooker_doubles
        """
        # This method is deprecated but kept for backward compatibility
        # Use the specific methods instead
        raise NotImplementedError("Use specific methods for each sport instead")

    @staticmethod
    def _find_group_sizes_for_total(total_teams: int, num_groups: int) -> Optional[List[int]]:
        """
        Find a combination of group sizes (6, 7, 8) that sum to total_teams with num_groups groups.
        """
        # Try all combinations of group sizes (6, 7, 8) with num_groups groups
        # that sum to total_teams
        for groups_of_6 in range(num_groups + 1):
            for groups_of_7 in range(num_groups - groups_of_6 + 1):
                groups_of_8 = num_groups - groups_of_6 - groups_of_7
                if groups_of_8 >= 0:
                    total = groups_of_6 * 6 + groups_of_7 * 7 + groups_of_8 * 8
                    if total == total_teams:
                        # Found a valid combination
                        group_sizes = [6] * groups_of_6 + [7] * groups_of_7 + [8] * groups_of_8
                        return group_sizes
        
        return None
    
    @staticmethod
    def distribute_teams_by_country(teams, num_groups, group_sizes):
        """
        Distribute teams from the same country evenly across groups.
        
        Args:
            teams: List of teams to distribute
            num_groups: Number of groups to create
            group_sizes: Size of each group
            
        Returns:
            Dict mapping group names to lists of teams
        """
        # Group teams by country
        teams_by_country = {}
        for team in teams:
            country = getattr(team, 'country', None) or "Unknown"
            if country not in teams_by_country:
                teams_by_country[country] = []
            teams_by_country[country].append(team)
        
        # Sort countries by number of teams (descending) to handle larger groups first
        sorted_countries = sorted(teams_by_country.items(), key=lambda x: len(x[1]), reverse=True)
        
        # Initialize groups
        groups = {}
        for i in range(num_groups):
            group_name = chr(65 + i)  # A, B, C, etc.
            groups[group_name] = []
        
        # Track how many teams from each country are in each group
        country_distribution = {country: [0] * num_groups for country in teams_by_country.keys()}
        
        # Distribute teams country by country
        for country, country_teams in sorted_countries:
            # For each country, distribute teams across groups to balance representation
            team_index = 0
            while team_index < len(country_teams):
                # Find the group with the least number of teams from this country
                min_country_count = min(country_distribution[country])
                target_group_index = country_distribution[country].index(min_country_count)
                
                # Check if we can add a team to this group (has space)
                group_name = chr(65 + target_group_index)
                if len(groups[group_name]) < group_sizes[target_group_index]:
                    # Add team to group
                    groups[group_name].append(country_teams[team_index])
                    country_distribution[country][target_group_index] += 1
                    team_index += 1
                else:
                    # This group is full, find next group with least country representation
                    # Sort groups by country count for this country
                    group_indices = list(range(num_groups))
                    group_indices.sort(key=lambda i: country_distribution[country][i])
                    
                    # Find first group that has space
                    team_placed = False
                    for group_idx in group_indices:
                        group_name = chr(65 + group_idx)
                        if len(groups[group_name]) < group_sizes[group_idx]:
                            groups[group_name].append(country_teams[team_index])
                            country_distribution[country][group_idx] += 1
                            team_placed = True
                            team_index += 1
                            break
                    
                    # If we couldn't place the team, we have a distribution problem
                    if not team_placed:
                        raise ValueError(f"Could not distribute teams from country {country} evenly across groups")
        
        return groups

    @staticmethod
    def generate_group_stage(team_ids: List[int], venue_ids: Optional[List[int]] = None, start_date=None, match_interval_days=1, sport_code: Optional[str] = None, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        if venue_ids is None:
            venue_ids = []
        """
        Generate complete group stage tournament with country-aware team distribution
        Updated to schedule matches consecutively without skipping days
        """
        if len(team_ids) < 6:
            raise ValueError("Minimum 6 teams required for group stage tournament")
        
        teams = Team.query.filter(Team.id.in_(team_ids)).all()
        if len(teams) != len(team_ids):
            raise ValueError("Some team IDs are invalid")
        
        # Get venues if provided
        venues = []
        if venue_ids:
            from app.models import Venue
            venues = Venue.query.filter(Venue.id.in_(venue_ids), Venue.is_active == True).all()
        
        # Clear existing scheduled matches ONLY for the teams involved in this new tournament
        # MODIFIED: Only clear future fixtures for the specific teams, not all matches
        GroupStageService.clear_future_fixtures(team_ids)
        
        # Calculate group structure automatically, passing sport_code for specific sports
        num_groups, group_sizes = GroupStageService.calculate_group_structure(len(teams), sport_code)
        
        # Assign teams to groups using country-aware distribution
        groups = GroupStageService.distribute_teams_by_country(teams, num_groups, group_sizes)
        
        # Create group assignments mapping
        group_assignments = {}
        for group_name, group_teams in groups.items():
            for team in group_teams:
                group_assignments[team.id] = group_name
        
        # Generate group stage matches without specific scheduling
        
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues] # type: ignore
        
        # Create all matches for all groups first
        all_group_matches = []
        for group_name, group_teams in groups.items():
            # Generate round-robin within group
            for i in range(len(group_teams)):
                for j in range(i + 1, len(group_teams)):
                    home_team = group_teams[i]
                    away_team = group_teams[j]
                    
                    # Randomly decide which team is home (50/50 chance)
                    if random.random() > 0.5:
                        home_team, away_team = away_team, home_team
                    
                    all_group_matches.append((group_name, home_team, away_team))
        
        # Create match objects without specific dates (as per project specification)
        matches_to_schedule = []
        
        # Use venue locations if available
        if venues:
            locations = [venue.name for venue in venues]
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count() # type: ignore
            venue_usage[venue.id] = current_matches
        
        for group_name, home_team, away_team in all_group_matches:
            # Select venue with least current usage for even distribution
            location = random.choice(locations)
            venue_id = None
            if venues:
                selected_venue = min(venues, key=lambda v: venue_usage[v.id]) # type: ignore
                location = selected_venue.name
                venue_id = selected_venue.id
                venue_usage[selected_venue.id] += 1
            
            match = Match(
                date=datetime.min,  # Use minimum datetime to indicate no time set
                location=location,
                home_team_id=home_team.id,
                away_team_id=away_team.id,
                status='scheduled',
                stage='group',
                group_name=f"Group {group_name}",
                round_number=1,
                venue_id=venue_id,
                tournament_id=tournament_id  # Associate with tournament if provided
            )
            db.session.add(match)
            matches_to_schedule.append(match)
        
        db.session.flush()  # Get IDs for the matches
        fixtures_created = len(matches_to_schedule)
        match_ids = [match.id for match in matches_to_schedule]
        db.session.commit()  # Make sure to commit the changes
        
        return {
            'fixtures_created': fixtures_created,
            'groups': groups,
            'group_assignments': group_assignments,
            'match_ids': match_ids,
            'num_groups': num_groups,
            'group_sizes': group_sizes
        }
    
    @staticmethod
    def _fallback_scheduling(all_group_matches: List[Tuple], venues: List[Venue], start_date: datetime, locations: List[str], tournament_id: Optional[int] = None) -> int:
        """
        Fallback scheduling method using the original approach
        """
        fixtures_created = 0
        current_date = start_date.replace(minute=0, second=0, microsecond=0)  # Round to nearest hour
        
        # Schedule matches consecutively starting from start_date with even venue distribution
        
        # Track venue usage for even distribution
        venue_usage = {venue.id: 0 for venue in venues} if venues else {}
        
        # Get current match counts per venue to ensure even distribution
        for venue in venues:
            current_matches = Match.query.filter_by(venue_id=venue.id).count()
            venue_usage[venue.id] = current_matches
        
        # Shuffle matches to distribute them across venues and days
        random.shuffle(all_group_matches)
        
        for group_name, home_team, away_team in all_group_matches:
            # Select venue with least current usage for even distribution
            selected_venue = None
            location = random.choice(locations)
            venue_id = None
            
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
                stage='group',
                group_name=f"Group {group_name}",
                round_number=1,
                venue_id=venue_id,
                tournament_id=tournament_id  # Associate with tournament if provided
            )
            db.session.add(match)
            fixtures_created += 1
        
        return fixtures_created
    
    @staticmethod
    def get_group_standings(tournament_id=None) -> Dict[str, List[Dict]]:
        """
        Calculate current group standings based on completed matches, optionally filtered by tournament_id
        """
        try:
            print("DEBUG: Starting get_group_standings")
            standings = {}
            # Get group stage matches, optionally filtered by tournament
            query = Match.query.filter_by(stage='group')
            if tournament_id:
                query = query.filter_by(tournament_id=tournament_id)
            all_matches = query.all()
            
            print(f"DEBUG: Found {len(all_matches)} group matches")
            
            # If no matches exist, return empty dict
            if not all_matches:
                print("DEBUG: No group matches found, returning empty dict")
                return {}
            
            # Initialize standings structure
            for match in all_matches:
                print(f"DEBUG: Processing match {match.id} in group {match.group_name}")
                group_name = match.group_name
                if group_name not in standings:
                    standings[group_name] = {}
                    print(f"DEBUG: Created new group {group_name}")
                
                # Initialize home team
                if match.home_team_id not in standings[group_name]:
                    print(f"DEBUG: Initializing home team {match.home_team_id}")
                    home_team = Team.query.get(match.home_team_id)
                    if home_team:  # Only add if team exists
                        standings[group_name][match.home_team_id] = {
                            'team': GroupStageService._serialize_team(home_team),
                            'played': 0,
                            'won': 0,
                            'drawn': 0,
                            'lost': 0,
                            'goals_for': 0,
                            'goals_against': 0,
                            'points': 0
                        }
                        print(f"DEBUG: Added home team {home_team.name}")
                    else:
                        print(f"DEBUG: Home team {match.home_team_id} not found in database")
                
                # Initialize away team
                if match.away_team_id not in standings[group_name]:
                    print(f"DEBUG: Initializing away team {match.away_team_id}")
                    away_team = Team.query.get(match.away_team_id)
                    if away_team:  # Only add if team exists
                        standings[group_name][match.away_team_id] = {
                            'team': GroupStageService._serialize_team(away_team),
                            'played': 0,
                            'won': 0,
                            'drawn': 0,
                            'lost': 0,
                            'goals_for': 0,
                            'goals_against': 0,
                            'points': 0
                        }
                        print(f"DEBUG: Added away team {away_team.name}")
                    else:
                        print(f"DEBUG: Away team {match.away_team_id} not found in database")
            
            # Calculate standings for completed matches
            completed_matches = [m for m in all_matches if m.status == 'completed']
            print(f"DEBUG: Found {len(completed_matches)} completed matches")
            
            for match in completed_matches:
                group_name = match.group_name
                print(f"DEBUG: Processing completed match {match.id} in group {group_name}")
                
                if (group_name in standings and 
                    match.home_team_id in standings[group_name] and 
                    match.away_team_id in standings[group_name]):
                    
                    home_stats = standings[group_name][match.home_team_id]
                    away_stats = standings[group_name][match.away_team_id]
                    
                    home_stats['played'] += 1
                    away_stats['played'] += 1
                    
                    home_stats['goals_for'] += match.home_score
                    home_stats['goals_against'] += match.away_score
                    away_stats['goals_for'] += match.away_score
                    away_stats['goals_against'] += match.home_score
                    
                    if match.home_score > match.away_score:
                        home_stats['won'] += 1
                        home_stats['points'] += 3
                        away_stats['lost'] += 1
                    elif match.away_score > match.home_score:
                        away_stats['won'] += 1
                        away_stats['points'] += 3
                        home_stats['lost'] += 1
                    else:
                        home_stats['drawn'] += 1
                        away_stats['drawn'] += 1
                        home_stats['points'] += 1
                        away_stats['points'] += 1
                    
                    print(f"DEBUG: Updated stats for match {match.id}: {match.home_score}-{match.away_score}")
            
            # Convert to sorted lists
            sorted_standings = {}
            for group_name, teams_dict in standings.items():
                teams_list = list(teams_dict.values())
                # Sort by points, then goal difference, then goals for
                teams_list.sort(key=lambda x: (
                    -x['points'], 
                    -(x['goals_for'] - x['goals_against']), 
                    -x['goals_for'],
                    x['team']['name'] if x['team'] else ''  # Handle None team
                ))
                sorted_standings[group_name] = teams_list
            
            print(f"DEBUG: Returning standings with {len(sorted_standings)} groups")
            return sorted_standings
            
        except Exception as e:
            print(f"ERROR in get_group_standings: {str(e)}")
            return {}  # Always return empty dict instead of None

    @staticmethod
    def get_tournament_progress(tournament_id=None):
        """Get current tournament progress, optionally filtered by tournament_id"""
        # Get all matches, optionally filtered by tournament
        query = Match.query
        if tournament_id:
            query = query.filter_by(tournament_id=tournament_id)
        
        all_matches = query.filter(
            (Match.stage == 'group') |
            (Match.stage == 'knockout') |
            (Match.stage == 'main_bracket')
        ).all()

        
        # Count matches by type
        group_matches = [m for m in all_matches if m.stage == 'group']
        knockout_matches = [m for m in all_matches if m.stage in ['knockout', 'main_bracket']]
        
        # Count completed matches
        completed_group = len([m for m in group_matches if m.status == 'completed'])
        completed_knockout = len([m for m in knockout_matches if m.status == 'completed'])
        
        # Get group standings for completeness check, filtered by tournament if specified
        standings = GroupStageService.get_group_standings(tournament_id)
        
        # Check if group stage is complete (all group matches completed)
        group_stage_complete = len(group_matches) > 0 and completed_group == len(group_matches)
        
        # Check if tournament is complete (final match completed)
        tournament_complete = False
        champion = None
        
        if knockout_matches:
            # Check for completed final match
            final_matches = [m for m in knockout_matches if m.is_third_place == False]
            if final_matches:
                final_round = max([m.round_number for m in final_matches])
                final_match = next((m for m in final_matches if m.round_number == final_round), None)
                if final_match and final_match.status == 'completed':
                    tournament_complete = True
                    # Determine champion
                    if final_match.home_score > final_match.away_score:
                        champion = final_match.home_team
                    elif final_match.away_score > final_match.home_score:
                        champion = final_match.away_team
        
        return {
            'total_matches': len(all_matches),
            'group_matches': len(group_matches),
            'knockout_matches': len(knockout_matches),
            'completed_group_matches': completed_group,
            'completed_knockout_matches': completed_knockout,
            'group_stage_complete': group_stage_complete,
            'tournament_complete': tournament_complete,
            'champion': champion
        }

    @staticmethod
    def get_group_matches(tournament_id=None):
        """Get all group matches organized by group and match day, optionally filtered by tournament_id"""
        try:
            # Get group stage matches, optionally filtered by tournament
            query = Match.query.filter_by(stage='group')
            if tournament_id:
                query = query.filter_by(tournament_id=tournament_id)
            matches = query.order_by(Match.date, Match.group_name).all()
            
            # Organize by group and match day
            grouped = {}
            for match in matches:
                group_name = match.group_name
                match_day = getattr(match, 'match_day', 'Match Day 1')
                
                if group_name not in grouped:
                    grouped[group_name] = {}
                
                if match_day not in grouped[group_name]:
                    grouped[group_name][match_day] = []
                
                grouped[group_name][match_day].append(match)
            
            return grouped
            
        except Exception as e:
            print(f"Error in get_group_matches: {e}")
            return {}

    @staticmethod
    def update_match_score(match_id: int, home_score: int, away_score: int) -> Match:
        """Update score for a group stage match"""
        match = Match.query.get_or_404(match_id)
        match.home_score = home_score
        match.away_score = away_score
        match.status = 'completed'
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return match

    @staticmethod
    def simulate_match_result(match_id: int) -> Match:
        """Simulate a random result for a match"""
        match = Match.query.get_or_404(match_id)
        
        if match.status == 'completed':
            return match
        
        # Generate realistic scores
        match.home_score = random.randint(30, 70)
        match.away_score = random.randint(30, 70)
        
        # Ensure no ties
        while match.home_score == match.away_score:
            if random.random() > 0.5:
                match.home_score += 1
            else:
                match.away_score += 1
        
        match.status = 'completed'
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return match

    @staticmethod
    def clear_future_fixtures(team_ids: Optional[List[int]] = None):
        """Clear all scheduled future matches, optionally limited to specific teams"""
        if team_ids:
            # Only clear matches involving these specific teams
            deleted_count = Match.query.filter(
                Match.status == 'scheduled',
                Match.date >= datetime.now(),
                db.or_(
                    Match.home_team_id.in_(team_ids),
                    Match.away_team_id.in_(team_ids)
                )
            ).delete()
        else:
            # Clear all future matches (previous behavior)
            deleted_count = Match.query.filter(
                Match.status == 'scheduled', 
                Match.date >= datetime.now()
            ).delete()
        db.session.commit()
        return deleted_count

    @staticmethod
    def get_all_teams():
        """Get all teams for selection"""
        return Team.query.order_by(Team.name).all()

    @staticmethod
    def validate_qualified_teams(teams_per_group: int = 2) -> List[Team]:
        """
        Validate qualified teams before generating knockout round
        """
        standings = GroupStageService.get_group_standings()
        
        if not standings:
            raise ValueError("No group standings available")
        
        qualified_teams = []
        issues = []
        
        for group_name, group_standings in standings.items():
            # Take top teams_per_group teams from each group
            group_qualified = group_standings[:teams_per_group]
            # Extract actual Team objects from the serialized team data
            for team_data in group_qualified:
                if team_data and 'team' in team_data:
                    team_dict = team_data['team']
                    if isinstance(team_dict, dict) and 'id' in team_dict:
                        # Convert serialized team back to actual Team object
                        team_obj = Team.query.get(team_dict['id'])
                        if team_obj:
                            qualified_teams.append(team_obj)
                    elif hasattr(team_dict, 'id'):
                        # Already a Team object
                        qualified_teams.append(team_dict)
            
            # Check for issues
            if len(group_standings) < teams_per_group:
                issues.append(f"Group {group_name} has only {len(group_standings)} teams, fewer than the required {teams_per_group}")
        
        if issues:
            raise ValueError("Issues found in group standings: " + "; ".join(issues))
        
        return qualified_teams

    @staticmethod
    def generate_knockout_round(teams_per_group: int = 2, start_date=None) -> int:
        """
        Generate knockout round matches from group stage results
        """
        # Get qualified teams
        qualified_teams = GroupStageService.validate_qualified_teams(teams_per_group)
        
        if len(qualified_teams) < 2:
            raise ValueError("Need at least 2 qualified teams for knockout round")
        
        # Determine if these teams belong to a specific tournament
        tournament_id = None
        if qualified_teams:
            # Check if all qualified teams belong to the same tournament
            team_tournaments = set()
            for team in qualified_teams:
                team_matches = Match.query.filter(
                    (Match.home_team_id == team.id) | (Match.away_team_id == team.id)
                ).filter(Match.tournament_id.isnot(None)).first()
                if team_matches:
                    team_tournaments.add(team_matches.tournament_id)
            
            # If all teams belong to the same tournament, use that tournament_id
            if len(team_tournaments) == 1:
                tournament_id = list(team_tournaments)[0]
        
        # Clear any existing scheduled knockout matches
        if tournament_id:
            Match.query.filter_by(stage='knockout', status='scheduled', tournament_id=tournament_id).delete()
        else:
            Match.query.filter_by(stage='knockout', status='scheduled').delete()
        
        fixtures_created = 0
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Shuffle teams for random matchups
        random.shuffle(qualified_teams)
        
        # Create knockout matches without specific dates
        for i in range(0, len(qualified_teams) - 1, 2):
            home_team = qualified_teams[i]
            away_team = qualified_teams[i + 1] if i + 1 < len(qualified_teams) else None
            
            if away_team:  # Create match only if we have two teams
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                    location=random.choice(locations),
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    status='scheduled',
                    stage='knockout',
                    round_number=1,
                    tournament_id=tournament_id  # Associate with tournament if applicable
                )
                db.session.add(match)
                fixtures_created += 1
            elif tournament_id:  # Handle odd number of teams (bye) with tournament_id
                # Handle odd number of teams (bye)
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                    location=random.choice(locations),
                    home_team_id=home_team.id,
                    away_team_id=None,
                    status='completed',  # Bye is automatically completed
                    stage='knockout',
                    round_number=1,
                    home_score=40,  # Automatic win
                    away_score=0,
                    tournament_id=tournament_id  # Associate with tournament if applicable
                )
                db.session.add(match)
                fixtures_created += 1
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return fixtures_created

    @staticmethod
    def generate_knockout_round_for_tournament(teams_per_group: int = 2, tournament_id: Optional[int] = None, start_date=None) -> int:
        """
        Generate knockout round matches from group stage results for a specific tournament
        """
        # Validate tournament if provided
        tournament = None
        if tournament_id:
            tournament = Tournament.query.get(tournament_id)
            if not tournament:
                raise ValueError(f"Tournament with ID {tournament_id} not found")
        
        # Get qualified teams for the specific tournament
        qualified_teams_data = GroupStageService.get_properly_qualified_teams(teams_per_group)
        
        # Filter teams to only those belonging to this tournament if tournament exists
        if tournament_id and tournament:
            # Get teams that belong to this tournament
            tournament_team_ids = {team.id for team in tournament.teams}
            # Handle both Team objects and serialized team dictionaries
            filtered_qualified_teams_data = []
            for team_data in qualified_teams_data:
                team = team_data['team']
                team_id = None
                if isinstance(team, dict) and 'id' in team:
                    team_id = team['id']
                elif hasattr(team, 'id'):
                    team_id = team.id
                
                if team_id and team_id in tournament_team_ids:
                    filtered_qualified_teams_data.append(team_data)
            
            qualified_teams_data = filtered_qualified_teams_data
        elif tournament_id and not tournament:
            # Tournament ID provided but not found
            raise ValueError(f"Tournament with ID {tournament_id} not found")
        
        # Extract team objects, handling both dictionaries and Team objects
        qualified_teams = []
        for team_data in qualified_teams_data:
            team = team_data['team']
            if isinstance(team, dict) and 'id' in team:
                # Convert serialized team back to actual Team object
                team_obj = Team.query.get(team['id'])
                if team_obj:
                    qualified_teams.append(team_obj)
            elif hasattr(team, 'id'):
                # Already a Team object
                qualified_teams.append(team)
        
        if len(qualified_teams) < 2:
            raise ValueError(f"Need at least 2 qualified teams for knockout round. Found {len(qualified_teams)} qualified teams.")
        
        # Clear any existing scheduled knockout matches for this tournament
        if tournament_id:
            Match.query.filter_by(stage='knockout', status='scheduled', tournament_id=tournament_id).delete()
        else:
            Match.query.filter_by(stage='knockout', status='scheduled').delete()
        
        fixtures_created = 0
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        # Shuffle teams for random matchups
        random.shuffle(qualified_teams)
        
        # Create knockout matches without specific dates
        for i in range(0, len(qualified_teams) - 1, 2):
            home_team = qualified_teams[i]
            away_team = qualified_teams[i + 1] if i + 1 < len(qualified_teams) else None
            
            if away_team:  # Create match only if we have two teams
                match = Match(
                    date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                    location=random.choice(locations),
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    status='scheduled',
                    stage='knockout',
                    round_number=1,
                    tournament_id=tournament_id  # Associate with tournament if applicable
                )
                db.session.add(match)
                fixtures_created += 1
        
        # Handle bye (odd number of teams)
        if len(qualified_teams) % 2 == 1:
            bye_team = qualified_teams[-1]
            match = Match(
                date=datetime.min,  # Use minimum datetime to indicate no time set (as per project specification)
                location=random.choice(locations),
                home_team_id=bye_team.id,
                away_team_id=None,
                status='completed',  # Bye is automatically completed
                stage='knockout',
                round_number=1,
                home_score=40,  # Automatic win
                away_score=0,
                tournament_id=tournament_id  # Associate with tournament
            )
            db.session.add(match)
            fixtures_created += 1
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()
        
        return fixtures_created

    @staticmethod
    def advance_knockout_winners():
        """
        Automatically advance winners to next round and create new rounds as needed
        """
        # Get all knockout matches ordered by round
        knockout_matches = Match.query.filter_by(stage='knockout').order_by(Match.round_number).all()
        
        if not knockout_matches:
            return
        
        # Group matches by round
        rounds = {}
        for match in knockout_matches:
            if match.round_number not in rounds:
                rounds[match.round_number] = []
            rounds[match.round_number].append(match)
        
        # Check each round to see if it's complete and set up next round
        for round_num in sorted(rounds.keys()):
            round_matches = rounds[round_num]
            
            # Check if all matches in this round are completed
            all_completed = all(match.status == 'completed' for match in round_matches)
            
            if all_completed:
                # Collect winners
                winners = []
                for match in round_matches:
                    if match.home_score > match.away_score:
                        winners.append(match.home_team_id)
                    elif match.away_score > match.home_score:
                        winners.append(match.away_team_id)
                    else:
                        # Handle draws randomly
                        winners.append(random.choice([match.home_team_id, match.away_team_id]))
                
                # Create next round if we have winners
                if winners and len(winners) > 1:
                    next_round = round_num + 1
                    locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
                    current_date = max(match.date for match in round_matches) + timedelta(days=3)
                    
                    # Determine tournament_id from existing matches in this round
                    tournament_id = None
                    if round_matches:
                        # Use the tournament_id from the first match in this round
                        tournament_id = round_matches[0].tournament_id
                    
                    # Clear any existing scheduled matches for next round
                    if tournament_id:
                        Match.query.filter_by(stage='knockout', round_number=next_round, status='scheduled', tournament_id=tournament_id).delete()
                    else:
                        Match.query.filter_by(stage='knockout', round_number=next_round, status='scheduled').delete()
                    
                    # Create matches for next round
                    for i in range(0, len(winners) - 1, 2):
                        home_team_id = winners[i]
                        away_team_id = winners[i + 1] if i + 1 < len(winners) else None
                        
                        match = Match(
                            date=current_date,
                            location=random.choice(locations),
                            home_team_id=home_team_id,
                            away_team_id=away_team_id,
                            status='scheduled',
                            stage='knockout',
                            round_number=next_round,
                            tournament_id=tournament_id  # Preserve tournament association
                        )
                        db.session.add(match)
        
        db.session.commit()
        
        # Automatically assign sequential match IDs (newest first)
        from .match_id_service import MatchIdService
        MatchIdService.assign_sequential_match_ids_newest_first()

    @staticmethod
    def get_tournament_champion():
        """
        Get the tournament champion if the final has been completed
        Also get 2nd and 3rd place teams
        IMPROVED: Better final match detection
        """
        # Find the final match - should be the match with highest round number that's not 3rd place
        final_match = Match.query.filter_by(
            stage='knockout', 
            is_third_place=False
        ).filter(
            Match.match_day.like('%Final%')
        ).first()
        
        # Fallback: if no match with "Final" in name, get highest round non-third-place match
        if not final_match:
            final_match = Match.query.filter_by(
                stage='knockout', 
                is_third_place=False
            ).order_by(Match.round_number.desc()).first()
        
        # Find 3rd place match
        third_place_match = Match.query.filter_by(
            stage='knockout', 
            is_third_place=True
        ).first()
        
        results = {
            'champion': None,
            'runner_up': None,
            'third_place': None
        }
        
        print(f"DEBUG: Final match found: {final_match.id if final_match else None}, status: {final_match.status if final_match else None}, match_day: {final_match.match_day if final_match else None}")
        
        if final_match and final_match.status == 'completed':
            print(f"DEBUG: Final completed: {final_match.home_team.name if final_match.home_team else 'TBD'} {final_match.home_score} - {final_match.away_score} {final_match.away_team.name if final_match.away_team else 'TBD'}")
            if final_match.home_score > final_match.away_score:
                results['champion'] = final_match.home_team
                results['runner_up'] = final_match.away_team
            else:
                results['champion'] = final_match.away_team
                results['runner_up'] = final_match.home_team
        
        if third_place_match and third_place_match.status == 'completed':
            if third_place_match.home_score > third_place_match.away_score:
                results['third_place'] = third_place_match.home_team
            else:
                results['third_place'] = third_place_match.away_team
        
        print(f"DEBUG: Champion results: {results['champion'].name if results['champion'] else None}")
        return results

    @staticmethod
    def is_group_stage_complete() -> bool:
        """Check if all group stage matches are completed"""
        group_matches = Match.query.filter_by(stage='group').all()
        completed_matches = [m for m in group_matches if m.status == 'completed']
        return len(completed_matches) == len(group_matches) and len(group_matches) > 0

    @staticmethod
    def is_group_stage_complete_for_tournament(tournament_id: int) -> bool:
        """Check if all group stage matches are completed for a specific tournament"""
        group_matches = Match.query.filter_by(stage='group', tournament_id=tournament_id).all()
        completed_matches = [m for m in group_matches if m.status == 'completed']
        return len(completed_matches) == len(group_matches) and len(group_matches) > 0

    # Add this improved method to your GroupStageService class

    @staticmethod
    def get_properly_qualified_teams(teams_per_group: int = 2) -> List[Dict]:
        """
        Get properly qualified teams with their actual group data and performance stats
        """
        standings = GroupStageService.get_group_standings()
        
        if not standings:
            raise ValueError("No group standings available")
        
        qualified_teams_data = []
        
        # Extract top teams from each group
        for group_name, group_standings in standings.items():
            if len(group_standings) < teams_per_group:
                continue
                
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                
                if not team_data or not team_data.get('team'):
                    continue
                    
                qualified_teams_data.append({
                    'team': team_data['team'],
                    'group': group_name,
                    'position': i + 1,
                    'points': team_data['points'],
                    'played': team_data['played'],
                    'won': team_data['won'],
                    'drawn': team_data['drawn'],
                    'lost': team_data['lost'],
                    'goals_for': team_data['goals_for'],
                    'goals_against': team_data['goals_against'],
                    'goal_difference': team_data['goals_for'] - team_data['goals_against']
                })
        
        if len(qualified_teams_data) < 2:
            raise ValueError(f"Only {len(qualified_teams_data)} teams qualified. Need at least 2 teams.")
        
        # Sort all qualified teams by performance (for seeding)
        qualified_teams_data.sort(key=lambda x: (
            -x['points'],
            -x['goal_difference'], 
            -x['goals_for'],
            x['team']['name']
        ))
        
        return qualified_teams_data

    @staticmethod
    def get_group_standings_for_tournament(tournament_id: Optional[int] = None) -> Dict[str, List[Dict]]:
        """
        Calculate current group standings based on completed matches for a specific tournament
        """
        return GroupStageService.get_group_standings(tournament_id)

    @staticmethod
    def get_properly_qualified_teams_for_tournament(teams_per_group: int = 2, tournament_id: Optional[int] = None) -> List[Dict]:
        """
        Get properly qualified teams with their actual group data and performance stats for a specific tournament
        """
        standings = GroupStageService.get_group_standings(tournament_id)
        
        if not standings:
            raise ValueError("No group standings available")
        
        qualified_teams_data = []
        
        # Extract top teams from each group
        for group_name, group_standings in standings.items():
            if len(group_standings) < teams_per_group:
                continue
                
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                
                if not team_data or not team_data.get('team'):
                    continue
                    
                qualified_teams_data.append({
                    'team': team_data['team'],
                    'group': group_name,
                    'position': i + 1,
                    'points': team_data['points'],
                    'played': team_data['played'],
                    'won': team_data['won'],
                    'drawn': team_data['drawn'],
                    'lost': team_data['lost'],
                    'goals_for': team_data['goals_for'],
                    'goals_against': team_data['goals_against'],
                    'goal_difference': team_data['goals_for'] - team_data['goals_against']
                })
        
        if len(qualified_teams_data) < 2:
            raise ValueError(f"Only {len(qualified_teams_data)} teams qualified. Need at least 2 teams.")
        
        # Sort all qualified teams by performance (for seeding)
        qualified_teams_data.sort(key=lambda x: (
            -x['points'],
            -x['goal_difference'], 
            -x['goals_for'],
            x['team']['name']
        ))
        
        return qualified_teams_data

    @staticmethod
    def get_knockout_team_status(teams_per_group: int = 2) -> Dict[str, Any]:
        """
        Get the current status of teams in the knockout stage:
        - Originally qualified teams
        - Currently remaining teams (still in tournament)
        - Eliminated teams (lost and out)
        - Power of 2 progression information
        """
        try:
            # Get original qualified teams
            qualified_teams_data = GroupStageService.get_properly_qualified_teams(teams_per_group)
            original_qualified = [item['team'] for item in qualified_teams_data]
            
            # Calculate original bracket structure
            N = len(original_qualified)
            L = 2 ** math.floor(math.log2(N))  # Target power of 2 bracket size
            teams_to_eliminate = N - L
            
            # Get all knockout matches
            knockout_matches = Match.query.filter_by(stage='knockout').all()
            
            # Track eliminated teams by finding losers of completed matches
            eliminated_teams = set()
            # Handle both Team objects and serialized team dictionaries
            remaining_teams = set()
            for team in original_qualified:
                if isinstance(team, dict) and 'id' in team:
                    remaining_teams.add(team['id'])
                elif hasattr(team, 'id'):
                    remaining_teams.add(team.id)
            
            # Process completed knockout matches to find eliminated teams
            completed_matches = [m for m in knockout_matches if m.status == 'completed']
            
            for match in completed_matches:
                if match.home_team_id and match.away_team_id:
                    # Determine loser
                    if match.home_score > match.away_score:
                        loser_id = match.away_team_id
                    elif match.away_score > match.home_score:
                        loser_id = match.home_team_id
                    else:
                        # Draw - need to determine elimination based on tournament rules
                        # For now, randomly eliminate one (in real tournament, this would be penalties)
                        loser_id = random.choice([match.home_team_id, match.away_team_id])
                    
                    # Add to eliminated if it was one of our original qualified teams
                    if loser_id in remaining_teams:
                        eliminated_teams.add(loser_id)
                        remaining_teams.remove(loser_id)
            
            # Convert IDs back to team objects
            remaining_team_objects = []
            eliminated_team_objects = []
            
            for team_data in qualified_teams_data:
                team = team_data['team']
                # Handle both Team objects and serialized team dictionaries
                team_id = team['id'] if isinstance(team, dict) and 'id' in team else getattr(team, 'id', None)
                
                if team_id in remaining_teams:
                    remaining_team_objects.append({
                        'team': team,
                        'group': team_data['group'],
                        'points': team_data['points'],
                        'status': 'remaining'
                    })
                elif team_id in eliminated_teams:
                    eliminated_team_objects.append({
                        'team': team,
                        'group': team_data['group'],
                        'points': team_data['points'],
                        'status': 'eliminated'
                    })
            
            # Calculate current position in tournament progression
            current_remaining_count = len(remaining_team_objects)
            teams_eliminated_so_far = len(eliminated_team_objects)
            
            # Check if we've reached the power of 2 target
            reached_power_of_2 = current_remaining_count <= L
            
            # Calculate next milestone
            next_power_of_2 = L
            if current_remaining_count > L:
                # Still need to eliminate more teams to reach power of 2
                teams_still_to_eliminate = current_remaining_count - L
            else:
                # We're in the power of 2 bracket, next milestone is half
                next_power_of_2 = L // 2 if L > 1 else 1
                teams_still_to_eliminate = current_remaining_count - next_power_of_2 if next_power_of_2 > 1 else 0
            
            return {
                'original_qualified': qualified_teams_data,
                'remaining_teams': remaining_team_objects,
                'eliminated_teams': eliminated_team_objects,
                'original_count': N,
                'current_remaining_count': current_remaining_count,
                'teams_eliminated_so_far': teams_eliminated_so_far,
                'target_bracket_size': L,
                'reached_power_of_2': reached_power_of_2,
                'next_power_of_2': next_power_of_2,
                'teams_still_to_eliminate': teams_still_to_eliminate,
                'elimination_progress': {
                    'phase': 'play_in' if current_remaining_count > L else 'bracket',
                    'percentage': (teams_eliminated_so_far / teams_to_eliminate * 100) if teams_to_eliminate > 0 else 100
                }
            }
            
        except Exception as e:
            # Return empty structure if there's an error
            return {
                'original_qualified': [],
                'remaining_teams': [],
                'eliminated_teams': [],
                'original_count': 0,
                'current_remaining_count': 0,
                'teams_eliminated_so_far': 0,
                'target_bracket_size': 0,
                'reached_power_of_2': False,
                'next_power_of_2': 0,
                'teams_still_to_eliminate': 0,
                'elimination_progress': {
                    'phase': 'unknown',
                    'percentage': 0
                }
            }

    @staticmethod
    def clear_all_fixtures():
        """
        Clear ALL fixtures (both played and scheduled) from the database
        """
        try:
            # Count before deletion for reporting
            total_matches = Match.query.count()
            group_matches = Match.query.filter_by(stage='group').count()
            knockout_matches = Match.query.filter_by(stage='knockout').count()
            completed_matches = Match.query.filter_by(status='completed').count()
            scheduled_matches = Match.query.filter_by(status='scheduled').count()
            
            # Delete all matches
            deleted_count = Match.query.delete()
            
            db.session.commit()
            
            return {
                'total_deleted': deleted_count,
                'group_matches': group_matches,
                'knockout_matches': knockout_matches,
                'completed_matches': completed_matches,
                'scheduled_matches': scheduled_matches
            }
            
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def clear_completed_fixtures_only():
        """
        Clear only completed fixtures, keep scheduled ones
        """
        try:
            # Count before deletion for reporting
            completed_matches = Match.query.filter_by(status='completed').count()
            
            # Delete only completed matches
            deleted_count = Match.query.filter_by(status='completed').delete()
            
            db.session.commit()
            
            return {
                'deleted_count': deleted_count,
                'completed_matches': completed_matches
            }
            
        except Exception as e:
            db.session.rollback()
            raise e

    @staticmethod
    def clear_tournament_fixtures(clear_groups=True, clear_knockout=True, clear_all=False):
        """
        Clear tournament fixtures with safety checks
        """
        try:
            deleted_counts = {
                'group_matches': 0,
                'knockout_matches': 0
            }
            
            # Safety check - don't allow clearing if there are completed matches
            if clear_groups or clear_all:
                completed_matches = Match.query.filter_by(
                    stage='group', 
                    status='completed'
                ).count()
                
                if completed_matches > 0:
                    raise ValueError(
                        f"Cannot clear group stage with {completed_matches} "
                        f"completed matches. Finish or delete matches manually."
                    )
                
                deleted_counts['group_matches'] = Match.query.filter_by(stage='group').delete()
            
            if clear_knockout or clear_all:
                deleted_counts['knockout_matches'] = Match.query.filter_by(stage='knockout').delete()
        
            db.session.commit()
            return deleted_counts
        
        except Exception as e:
            print(f"ERROR in clear_tournament_fixtures: {str(e)}")
            return {}

    @staticmethod
    def get_qualified_teams_for_next_round():
        """
        Get the current list of teams qualified for the main bracket
        (teams with byes + completed play-in winners)
        """
        standings = GroupStageService.get_group_standings()
        teams_per_group = 2  # Adjust as needed
        
        # Get teams with byes (top teams by points)
        all_qualified_teams = []
        for group_name, group_standings in standings.items():
            for i in range(min(teams_per_group, len(group_standings))):
                team_data = group_standings[i]
                if team_data and team_data.get('team'):
                    all_qualified_teams.append({
                        'team': team_data['team'],
                        'points': team_data['points'],
                        'goal_difference': team_data['goals_for'] - team_data['goals_against'],
                        'goals_for': team_data['goals_for']
                    })
        
        # Sort by performance
        all_qualified_teams.sort(key=lambda x: (
            -x['points'], 
            -x['goal_difference'], 
            -x['goals_for']
        ))
        
        qualified_teams = [item['team'] for item in all_qualified_teams]
        
        # Calculate how many get byes vs play-in
        N = len(qualified_teams)
        L = 2 ** math.floor(math.log2(N))
        teams_to_eliminate = N - L
        play_in_games = teams_to_eliminate
        byes = N - (play_in_games * 2)
        
        # Get teams with byes
        teams_with_byes = qualified_teams[:byes] if byes > 0 else []
        
        # Get play-in winners
        play_in_winners = []
        play_in_matches = Match.query.filter_by(
            stage='knockout', 
            round_number=0, 
            status='completed'
        ).all()
        
        for match in play_in_matches:
            if match.home_score > match.away_score:
                play_in_winners.append(match.home_team)
            elif match.away_score > match.home_score:
                play_in_winners.append(match.away_team)
            else:
                # Handle draws - could be penalties, random, etc.
                play_in_winners.append(random.choice([match.home_team, match.away_team]))
        
        # Combine for final bracket (teams with byes + play-in winners)
        final_bracket_teams = teams_with_byes + play_in_winners
        
        return {
            'bracket_teams': final_bracket_teams,
            'teams_with_byes': teams_with_byes,
            'play_in_winners': play_in_winners,
            'bracket_size': len(final_bracket_teams)
        }

    @staticmethod
    def has_completed_knockout_matches_for_advancement():
        """
        Check if there are completed knockout matches that can be advanced to next rounds
        Returns True if advancement is possible, False otherwise
        """
        knockout_matches = Match.query.filter_by(stage='knockout').all()
        
        if not knockout_matches:
            return False
        
        # Group by round
        rounds = {}
        for match in knockout_matches:
            if match.round_number not in rounds:
                rounds[match.round_number] = []
            rounds[match.round_number].append(match)
        
        # Check if there are any completed rounds that can be advanced
        for round_num in sorted(rounds.keys()):
            round_matches = rounds[round_num]
            all_completed = all(match.status == 'completed' for match in round_matches)
            
            if all_completed:
                # For play-in round (0), check if round 1 needs updates
                if round_num == 0:
                    round_1_matches = rounds.get(1, [])
                    # Check if round 1 has empty slots that need play-in winners
                    for match in round_1_matches:
                        if match.home_team_id is None or match.away_team_id is None:
                            return True
                else:
                    # For main bracket rounds, check if next round doesn't exist yet
                    next_round_num = round_num + 1
                    if next_round_num not in rounds:
                        return True
                    
        return False
    
    @staticmethod
    def delete_team_from_group_standings(team_id: int) -> Dict[str, Any]:
        """
        Delete a team from group standings and all its matches.
        This is an alias for delete_team_and_matches for convenience.
        
        Args:
            team_id: The ID of the team to delete from standings
            
        Returns:
            Dict with deletion results including counts of deleted matches and status
        """
        return GroupStageService.delete_team_and_matches(team_id)

    @staticmethod
    def delete_team_and_matches(team_id: int) -> Dict[str, Any]:
        """
        Delete a team and all its matches from the tournament.
        
        Args:
            team_id: The ID of the team to delete
            
        Returns:
            Dict with deletion results including counts of deleted matches and status
        """
        try:
            # Get the team to delete
            team = Team.query.get(team_id)
            if not team:
                return {
                    'success': False,
                    'message': f'Team with ID {team_id} not found',
                    'deleted_matches': 0,
                    'deleted_team': False
                }
            
            team_name = team.name
            
            # Find all matches involving this team (both home and away)
            matches_to_delete = Match.query.filter(
                (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
            ).all()
            
            # Count matches before deletion
            matches_count = len(matches_to_delete)
            
            # Delete all matches involving this team
            for match in matches_to_delete:
                db.session.delete(match)
            
            # Delete the team itself
            db.session.delete(team)
            
            # Commit all deletions
            db.session.commit()
            
            # Log the team deletion with matches
            from .audit_service import AuditService
            AuditService.log_action(
                action='DELETE_TEAM_AND_MATCHES',
                entity_type='Team',
                entity_id=team_id,
                details={
                    'team_name': team_name,
                    'matches_deleted': matches_count
                }
            )
            
            return {
                'success': True,
                'message': f'Successfully deleted team "{team_name}" and {matches_count} associated matches',
                'deleted_matches': matches_count,
                'deleted_team': True,
                'team_name': team_name
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error deleting team and matches: {str(e)}',
                'deleted_matches': 0,
                'deleted_team': False
            }

    @staticmethod
    def _serialize_team(team):
        """Serialize a Team object to a dictionary."""
        if not team:
            return None
        return {
            'id': team.id,
            'name': team.name,
            'coach': team.coach,
            'sport_id': team.sport_id,
            'country': team.country,
            'municipality': team.municipality,
            'created_at': team.created_at.isoformat() if team.created_at else None
        }

    @staticmethod
    def remove_team_from_tournament(team_id: int, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Remove a team from a tournament and delete all its matches in that tournament.
        This is different from delete_team_and_matches as it only removes the team from 
        a specific tournament rather than deleting the team entirely.
        
        Args:
            team_id: The ID of the team to remove
            tournament_id: Optional tournament ID to limit removal to specific tournament
            
        Returns:
            Dict with removal results including counts of deleted matches and status
        """
        try:
            # Get the team
            team = Team.query.get(team_id)
            if not team:
                return {
                    'success': False,
                    'message': f'Team with ID {team_id} not found',
                    'deleted_matches': 0,
                    'removed_team': False
                }
            
            team_name = team.name
            
            # Get the tournament if tournament_id is specified
            tournament = None
            if tournament_id:
                tournament = Tournament.query.get(tournament_id)
                if not tournament:
                    return {
                        'success': False,
                        'message': f'Tournament with ID {tournament_id} not found',
                        'deleted_matches': 0,
                        'removed_team': False
                    }
                
                # Remove team from tournament association if team is part of the tournament
                if team in tournament.teams:
                    tournament.teams.remove(team)
            
            # Find all matches involving this team
            matches_query = Match.query.filter(
                (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
            )
            
            # If tournament_id is specified, limit to that tournament
            if tournament_id:
                matches_query = matches_query.filter(Match.tournament_id == tournament_id)
            
            matches_to_delete = matches_query.all()
            
            # Count matches before deletion
            matches_count = len(matches_to_delete)
            
            # Delete all matches involving this team (in the specified tournament)
            for match in matches_to_delete:
                db.session.delete(match)
            
            # Commit all deletions and team removal from tournament
            db.session.commit()
            
            # Log the team removal
            from .audit_service import AuditService
            AuditService.log_action(
                action='REMOVE_TEAM_FROM_TOURNAMENT',
                entity_type='Team',
                entity_id=team_id,
                details={
                    'team_name': team_name,
                    'matches_deleted': matches_count,
                    'tournament_id': tournament_id
                }
            )
            
            tournament_info = f" from tournament {tournament_id}" if tournament_id else ""
            return {
                'success': True,
                'message': f'Successfully removed team "{team_name}"{tournament_info} and deleted {matches_count} associated matches',
                'deleted_matches': matches_count,
                'removed_team': True,
                'team_name': team_name
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error removing team from tournament: {str(e)}',
                'deleted_matches': 0,
                'removed_team': False
            }

            if round_num + 1 not in rounds:
                return True
            else:
                # Check if next round has empty slots
                next_round_matches = rounds[round_num + 1]
                for match in next_round_matches:
                    if match.home_team_id is None or match.away_team_id is None:
                        return True
        
        return False

    @staticmethod
    def get_remaining_teams_after_play_in(teams_per_group: int = 2):
        """
        Get the list of remaining teams after play-in matches are completed
        Returns teams with byes + play-in winners (power of 2 achieved)
        """
        # Get all qualified teams from group stage
        qualified_teams_data = GroupStageService.get_properly_qualified_teams(teams_per_group)
        qualified_teams = [item['team'] for item in qualified_teams_data]
        
        # Calculate bracket structure
        N = len(qualified_teams)
        L = 2 ** math.floor(math.log2(N))  # Target power of 2
        teams_to_eliminate = N - L
        play_in_games = teams_to_eliminate
        
        # Sort teams by performance (best teams get byes)
        qualified_teams_data.sort(key=lambda x: (
            -x['points'], 
            -x['goal_difference'], 
            -x['goals_for']
        ))
        
        sorted_teams = [item['team'] for item in qualified_teams_data]
        
        # Teams with byes (top performing teams)
        teams_with_byes = sorted_teams[:N - play_in_games * 2] if play_in_games > 0 else sorted_teams

    @staticmethod
    def swap_teams_between_groups(team1_id: int, team2_id: int, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Swap two teams between their respective groups in a tournament.
        
        Args:
            team1_id: ID of the first team to swap
            team2_id: ID of the second team to swap
            tournament_id: Optional tournament ID to limit swap to specific tournament
            
        Returns:
            Dict with swap results including success status and messages
        """
        try:
            # Get the teams
            team1 = Team.query.get(team1_id)
            team2 = Team.query.get(team2_id)
            
            if not team1 or not team2:
                return {
                    'success': False,
                    'message': f'One or both teams not found (IDs: {team1_id}, {team2_id})',
                    'swapped_teams': False
                }
            
            # Verify teams are in the same tournament if tournament_id is specified
            if tournament_id:
                # Check if both teams are in the specified tournament
                tournament = Tournament.query.get(tournament_id)
                if not tournament:
                    return {
                        'success': False,
                        'message': f'Tournament with ID {tournament_id} not found',
                        'swapped_teams': False
                    }
                
                # Check if both teams are part of this tournament
                team1_in_tournament = team1 in tournament.teams
                team2_in_tournament = team2 in tournament.teams
                
                if not team1_in_tournament or not team2_in_tournament:
                    return {
                        'success': False,
                        'message': f'Both teams must be part of the same tournament',
                        'swapped_teams': False
                    }
            
            # Find matches involving these teams to get their current groups
            team1_matches = Match.query.filter(
                (Match.home_team_id == team1_id) | (Match.away_team_id == team1_id)
            )
            
            team2_matches = Match.query.filter(
                (Match.home_team_id == team2_id) | (Match.away_team_id == team2_id)
            )
            
            # If tournament_id is specified, filter matches to that tournament
            if tournament_id:
                team1_matches = team1_matches.filter(Match.tournament_id == tournament_id)
                team2_matches = team2_matches.filter(Match.tournament_id == tournament_id)
            
            team1_matches = team1_matches.all()
            team2_matches = team2_matches.all()
            
            # Extract group names from matches
            team1_group = None
            team2_group = None
            
            # Get the first group match for each team to determine their current groups
            for match in team1_matches:
                if match.stage == 'group' and match.group_name:
                    team1_group = match.group_name
                    break
            
            for match in team2_matches:
                if match.stage == 'group' and match.group_name:
                    team2_group = match.group_name
                    break
            
            if not team1_group or not team2_group:
                return {
                    'success': False,
                    'message': f'Could not determine groups for teams. Both teams must be assigned to groups.',
                    'swapped_teams': False
                }
            
            # Update all matches to swap the group names for these teams
            updated_matches_count = 0
            
            # Update team1's matches
            for match in team1_matches:
                if match.stage == 'group':
                    # Change team1's group to team2's group
                    match.group_name = team2_group
                    updated_matches_count += 1
            
            # Update team2's matches
            for match in team2_matches:
                if match.stage == 'group':
                    # Change team2's group to team1's group
                    match.group_name = team1_group
                    updated_matches_count += 1
            
            # Commit changes
            db.session.commit()
            
            # Log the team swap
            from .audit_service import AuditService
            AuditService.log_action(
                action='SWAP_TEAMS_BETWEEN_GROUPS',
                entity_type='Team',
                entity_id=None,
                details={
                    'team1_id': team1_id,
                    'team1_name': team1.name,
                    'team2_id': team2_id,
                    'team2_name': team2.name,
                    'team1_old_group': team1_group,
                    'team1_new_group': team2_group,
                    'team2_old_group': team2_group,
                    'team2_new_group': team1_group,
                    'tournament_id': tournament_id,
                    'matches_updated': updated_matches_count
                }
            )
            
            return {
                'success': True,
                'message': f'Successfully swapped teams "{team1.name}" (Group {team1_group}) and "{team2.name}" (Group {team2_group})',
                'swapped_teams': True,
                'team1_name': team1.name,
                'team2_name': team2.name,
                'team1_old_group': team1_group,
                'team1_new_group': team2_group,
                'team2_old_group': team2_group,
                'team2_new_group': team1_group,
                'matches_updated': updated_matches_count
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error swapping teams: {str(e)}',
                'swapped_teams': False
            }

    @staticmethod
    def add_team_to_group(team_id: int, tournament_id: int, group_name: str) -> Dict[str, Any]:
        """
        Add a team to a specific group in a tournament.
        
        Args:
            team_id: ID of the team to add
            tournament_id: ID of the tournament
            group_name: Name of the group to add the team to
            
        Returns:
            Dict with success status and message
        """
        try:
            from app import db
            from app.models import Team, Tournament, Match
            
            # Get the team and tournament
            team = Team.query.get(team_id)
            tournament = Tournament.query.get(tournament_id)
            
            if not team:
                return {
                    'success': False,
                    'message': f'Team with ID {team_id} not found'
                }
            
            if not tournament:
                return {
                    'success': False,
                    'message': f'Tournament with ID {tournament_id} not found'
                }
            
            # Check if team is already in tournament
            if team not in tournament.teams:
                return {
                    'success': False,
                    'message': f'Team "{team.name}" is not part of tournament "{tournament.name}"'
                }
            
            # Get existing matches for this team in this tournament
            existing_matches = Match.query.filter(
                Match.tournament_id == tournament_id,
                ((Match.home_team_id == team_id) | (Match.away_team_id == team_id))
            ).all()
            
            # If team already has matches, update their group name
            if existing_matches:
                # Update group name for all existing matches
                for match in existing_matches:
                    match.group_name = group_name
                
                db.session.commit()
                
                return {
                    'success': True,
                    'message': f'Updated team "{team.name}" to group "{group_name}" in tournament "{tournament.name}"',
                    'updated_matches': len(existing_matches)
                }
            else:
                # If no existing matches, we need to create them
                # This is a simplified version - in a real implementation, you might want to
                # generate matches for this team against other teams in the group
                
                # For now, we'll just return success since the team is now in the tournament
                # and can be assigned to the group
                return {
                    'success': True,
                    'message': f'Added team "{team.name}" to group "{group_name}" in tournament "{tournament.name}"',
                    'created_matches': 0
                }
                
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error adding team to group: {str(e)}'
            }

    @staticmethod
    def add_team_to_new_group(team_id: int, tournament_id: int, group_name: str = None) -> Dict[str, Any]:
        """
        Add a team to a new group in a tournament.
        
        Args:
            team_id: ID of the team to add
            tournament_id: ID of the tournament
            group_name: Name of the group to add the team to (optional, will be generated if not provided)
            
        Returns:
            Dict with addition results including success status and messages
        """
        try:
            from .models import Team, Tournament, Match
            from datetime import datetime, timedelta
            
            # Get the team and tournament
            team = Team.query.get(team_id)
            tournament = Tournament.query.get(tournament_id)
            
            if not team:
                return {
                    'success': False,
                    'message': f'Team with ID {team_id} not found',
                    'added_team': False
                }
            
            if not tournament:
                return {
                    'success': False,
                    'message': f'Tournament with ID {tournament_id} not found',
                    'added_team': False
                }
            
            # Add team to tournament if not already part of it
            if team not in tournament.teams:
                tournament.teams.append(team)
            
            # Generate a group name if not provided
            if not group_name:
                # Find existing groups in this tournament
                existing_matches = Match.query.filter_by(tournament_id=tournament_id, stage='group').all()
                existing_group_names = set(match.group_name for match in existing_matches if match.group_name)
                
                # Generate a new group name (A, B, C, etc. or Group 1, Group 2, etc.)
                if not existing_group_names:
                    group_name = "Group A"
                else:
                    # Try to find the next letter in sequence
                    existing_letters = [name.replace("Group ", "") for name in existing_group_names if name.startswith("Group ")]
                    if existing_letters:
                        # Sort letters and find next one
                        existing_letters.sort()
                        last_letter = existing_letters[-1]
                        if len(last_letter) == 1 and 'A' <= last_letter <= 'Z':
                            next_letter = chr(ord(last_letter) + 1)
                            if next_letter <= 'Z':
                                group_name = f"Group {next_letter}"
                            else:
                                group_name = f"Group {len(existing_group_names) + 1}"
                        else:
                            group_name = f"Group {len(existing_group_names) + 1}"
                    else:
                        group_name = f"Group {len(existing_group_names) + 1}"
            
            # Create a placeholder match for this team in the new group
            # This is needed to track which group the team belongs to
            placeholder_match = Match(
                date=datetime.now() + timedelta(days=1),
                location="TBD",
                home_team_id=team_id,
                away_team_id=None,  # Placeholder, no opponent yet
                status='scheduled',
                stage='group',
                group_name=group_name,
                round_number=0,  # Placeholder round
                tournament_id=tournament_id
            )
            db.session.add(placeholder_match)
            
            db.session.commit()
            
            # Log the team addition
            from .audit_service import AuditService
            AuditService.log_action(
                action='ADD_TEAM_TO_NEW_GROUP',
                entity_type='Team',
                entity_id=team_id,
                details={
                    'team_name': team.name,
                    'tournament_id': tournament_id,
                    'group_name': group_name
                }
            )
            
            return {
                'success': True,
                'message': f'Successfully added team "{team.name}" to {group_name}',
                'added_team': True,
                'team_name': team.name,
                'group_name': group_name
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error adding team to new group: {str(e)}',
                'added_team': False
            }



        
        # Get play-in winners
        play_in_matches = Match.query.filter_by(
            stage='knockout', 
            round_number=0, 
            status='completed'
        ).all()
        
        play_in_winners = []
        for match in play_in_matches:
            if match.home_score > match.away_score:
                play_in_winners.append(match.home_team)
            elif match.away_score > match.home_score:
                play_in_winners.append(match.away_team)
            else:
                # Handle draws - could be penalties, random, etc.
                play_in_winners.append(random.choice([match.home_team, match.away_team]))
        
        # Combine for final bracket (teams with byes + play-in winners)
        final_bracket_teams = teams_with_byes + play_in_winners
        
        # The remaining teams are the final bracket teams
        remaining_teams = final_bracket_teams
        
        # Create detailed team information with seeds
        remaining_teams_with_details = []
        for i, team in enumerate(final_bracket_teams):
            # Determine if team got a bye or won play-in
            source = "Bye" if team in teams_with_byes else "Play-in Winner"
            seed = i + 1
            
            remaining_teams_with_details.append({
                'team': team,
                'seed': seed,
                'source': source,
                'points': next((item['points'] for item in qualified_teams_data if item['team'] == team), 0),
                'goal_difference': next((item['goal_difference'] for item in qualified_teams_data if item['team'] == team), 0),
                'goals_for': next((item['goals_for'] for item in qualified_teams_data if item['team'] == team), 0)
            })
        
        return {
            'remaining_teams': remaining_teams_with_details,
            'total_remaining': len(remaining_teams),
            'bracket_size': L,
            'teams_with_byes': len(teams_with_byes),
            'play_in_winners': len(play_in_winners),
            'power_of_2_achieved': len(remaining_teams) == L
        }

    @staticmethod
    def get_remaining_teams_after_play_in_for_tournament(teams_per_group: int = 2, tournament_id: Optional[int] = None):
        """
        Get the list of remaining teams after play-in matches are completed for a specific tournament
        Returns teams with byes + play-in winners (power of 2 achieved)
        """
        # Get all qualified teams from group stage for this tournament
        qualified_teams_data = GroupStageService.get_properly_qualified_teams_for_tournament(teams_per_group, tournament_id)
        qualified_teams = [item['team'] for item in qualified_teams_data]
        
        # Calculate bracket structure
        N = len(qualified_teams)
        L = 2 ** math.floor(math.log2(N))  # Target power of 2
        teams_to_eliminate = N - L
        play_in_games = teams_to_eliminate
        
        # Sort all qualified teams by performance (for seeding)
        qualified_teams_data.sort(key=lambda x: (
            -x['points'],
            -x['goal_difference'], 
            -x['goals_for'],
            x['team'].name  # Changed from x['team']['name'] to x['team'].name
        ))
        
        return qualified_teams_data

        # Sort teams by performance (best teams get byes)
        qualified_teams_data.sort(key=lambda x: (
            -x['points'], 
            -x['goal_difference'], 
            -x['goals_for']
        ))
        
        sorted_teams = [item['team'] for item in qualified_teams_data]
        
        # Teams with byes (top performing teams)
        teams_with_byes = sorted_teams[:N - play_in_games * 2] if play_in_games > 0 else sorted_teams
        
        # Get play-in winners for this tournament
        play_in_query = Match.query.filter_by(
            stage='knockout', 
            round_number=0, 
            status='completed'
        )
        if tournament_id:
            play_in_query = play_in_query.filter_by(tournament_id=tournament_id)
        play_in_matches = play_in_query.all()
        
        play_in_winners = []
        for match in play_in_matches:
            if match.home_score > match.away_score:
                play_in_winners.append(match.home_team)
            elif match.away_score > match.home_score:
                play_in_winners.append(match.away_team)
            else:
                # Handle draws - could be penalties, random, etc.
                play_in_winners.append(random.choice([match.home_team, match.away_team]))
        
        # Combine for final bracket (teams with byes + play-in winners)
        final_bracket_teams = teams_with_byes + play_in_winners
        
        # The remaining teams are the final bracket teams
        remaining_teams = final_bracket_teams
        
        # Create detailed team information with seeds
        remaining_teams_with_details = []
        for i, team in enumerate(final_bracket_teams):
            # Determine if team got a bye or won play-in
            source = "Bye" if team in teams_with_byes else "Play-in Winner"
            seed = i + 1
            
            remaining_teams_with_details.append({
                'team': team,
                'seed': seed,
                'source': source,
                'points': next((item['points'] for item in qualified_teams_data if item['team'] == team), 0),
                'goal_difference': next((item['goal_difference'] for item in qualified_teams_data if item['team'] == team), 0),
                'goals_for': next((item['goals_for'] for item in qualified_teams_data if item['team'] == team), 0)
            })
        
        return {
            'remaining_teams': remaining_teams_with_details,
            'total_remaining': len(remaining_teams),
            'bracket_size': L,
            'teams_with_byes': len(teams_with_byes),
            'play_in_winners': len(play_in_winners),
            'power_of_2_achieved': len(remaining_teams) == L
        }

    @staticmethod
    def get_play_in_round_info(teams_per_group: int = 2) -> Dict[str, Any]:
        """
        Get detailed information about play-in round requirements and status
        """
        try:
            # Get qualified teams from group stage
            qualified_teams_data = GroupStageService.get_properly_qualified_teams(teams_per_group)
            qualified_teams = [item['team'] for item in qualified_teams_data]
            
            # Sort by performance (best to worst)
            qualified_teams_data.sort(key=lambda x: (
                -x['points'], 
                -x['goal_difference'], 
                -x['goals_for']
            ))
            
            sorted_teams = [item['team'] for item in qualified_teams_data]
            
            # Calculate bracket structure
            N = len(qualified_teams)
            L = 2 ** math.floor(math.log2(N))  # Target power of 2
            teams_to_eliminate = N - L
            play_in_games = teams_to_eliminate
            
            # Determine which teams get byes vs play-in
            teams_with_byes = sorted_teams[:N - play_in_games * 2] if play_in_games > 0 else sorted_teams
            play_in_teams = sorted_teams[-play_in_games * 2:] if play_in_games > 0 else []
            
            # Get current play-in match status
            play_in_matches = Match.query.filter_by(stage='knockout', round_number=0).all()
            completed_play_in = [m for m in play_in_matches if m.status == 'completed']
            
            # Check if main bracket exists
            main_bracket_query1 = Match.query.filter_by(stage='knockout', round_number=1)
            main_bracket_query2 = Match.query.filter_by(stage='main_bracket')
            main_bracket_exists = (main_bracket_query1.count() > 0 or main_bracket_query2.count() > 0)
            
            return {
                'total_qualified_teams': N,
                'target_bracket_size': L,
                'teams_to_eliminate': teams_to_eliminate,
                'play_in_games_needed': play_in_games,
                'needs_play_in': play_in_games > 0,
                'teams_with_byes': [{
                    'team': team,
                    'rank': i + 1,
                    'points': qualified_teams_data[i]['points'],
                    'goal_difference': qualified_teams_data[i]['goal_difference']
                } for i, team in enumerate(teams_with_byes)],
                'play_in_teams': [{
                    'team': team,
                    'rank': N - len(play_in_teams) + i + 1,
                    'points': next(item['points'] for item in qualified_teams_data if item['team'] == team),
                    'goal_difference': next(item['goal_difference'] for item in qualified_teams_data if item['team'] == team)
                } for i, team in enumerate(play_in_teams)],
                'play_in_matches_created': len(play_in_matches),
                'play_in_matches_completed': len(completed_play_in),
                'play_in_complete': len(play_in_matches) > 0 and len(completed_play_in) == len(play_in_matches),
                'main_bracket_exists': main_bracket_exists,
                'ready_for_main_bracket': (play_in_games == 0) or (len(completed_play_in) == play_in_games and not main_bracket_exists)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'total_qualified_teams': 0,
                'target_bracket_size': 0,
                'teams_to_eliminate': 0,
                'play_in_games_needed': 0,
                'needs_play_in': False,
                'teams_with_byes': [],
                'play_in_teams': [],
                'play_in_matches_created': 0,
                'play_in_matches_completed': 0,
                'play_in_complete': False,
                'main_bracket_exists': False,
                'ready_for_main_bracket': False
            }

    @staticmethod
    def get_play_in_round_info_for_tournament(teams_per_group: int = 2, tournament_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get detailed information about play-in round requirements and status for a specific tournament
        """
        try:
            # Get qualified teams from group stage for this tournament
            qualified_teams_data = GroupStageService.get_properly_qualified_teams_for_tournament(teams_per_group, tournament_id)
            qualified_teams = [item['team'] for item in qualified_teams_data]
            
            # Sort by performance (best to worst)
            qualified_teams_data.sort(key=lambda x: (
                -x['points'], 
                -x['goal_difference'], 
                -x['goals_for']
            ))
            
            sorted_teams = [item['team'] for item in qualified_teams_data]
            
            # Calculate bracket structure
            N = len(qualified_teams)
            L = 2 ** math.floor(math.log2(N))  # Target power of 2
            teams_to_eliminate = N - L
            play_in_games = teams_to_eliminate
            
            # Determine which teams get byes vs play-in
            teams_with_byes = sorted_teams[:N - play_in_games * 2] if play_in_games > 0 else sorted_teams
            play_in_teams = sorted_teams[-play_in_games * 2:] if play_in_games > 0 else []
            
            # Get current play-in match status for this tournament
            play_in_query = Match.query.filter_by(stage='knockout', round_number=0)
            if tournament_id:
                play_in_query = play_in_query.filter_by(tournament_id=tournament_id)
            play_in_matches = play_in_query.all()
            completed_play_in = [m for m in play_in_matches if m.status == 'completed']
            
            # Check if main bracket exists for this tournament
            main_bracket_query1 = Match.query.filter_by(stage='knockout', round_number=1)
            main_bracket_query2 = Match.query.filter_by(stage='main_bracket')
            if tournament_id:
                main_bracket_query1 = main_bracket_query1.filter_by(tournament_id=tournament_id)
                main_bracket_query2 = main_bracket_query2.filter_by(tournament_id=tournament_id)
            main_bracket_exists = (main_bracket_query1.count() > 0 or main_bracket_query2.count() > 0)
            
            return {
                'total_qualified_teams': N,
                'target_bracket_size': L,
                'teams_to_eliminate': teams_to_eliminate,
                'play_in_games_needed': play_in_games,
                'needs_play_in': play_in_games > 0,
                'teams_with_byes': [{
                    'team': team,
                    'rank': i + 1,
                    'points': qualified_teams_data[i]['points'],
                    'goal_difference': qualified_teams_data[i]['goal_difference']
                } for i, team in enumerate(teams_with_byes)],
                'play_in_teams': [{
                    'team': team,
                    'rank': N - len(play_in_teams) + i + 1,
                    'points': next(item['points'] for item in qualified_teams_data if item['team'] == team),
                    'goal_difference': next(item['goal_difference'] for item in qualified_teams_data if item['team'] == team)
                } for i, team in enumerate(play_in_teams)],
                'play_in_matches_created': len(play_in_matches),
                'play_in_matches_completed': len(completed_play_in),
                'play_in_complete': len(play_in_matches) > 0 and len(completed_play_in) == len(play_in_matches),
                'main_bracket_exists': main_bracket_exists,
                'ready_for_main_bracket': (play_in_games == 0) or (len(completed_play_in) == play_in_games and not main_bracket_exists)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'total_qualified_teams': 0,
                'target_bracket_size': 0,
                'teams_to_eliminate': 0,
                'play_in_games_needed': 0,
                'needs_play_in': False,
                'teams_with_byes': [],
                'play_in_teams': [],
                'play_in_matches_created': 0,
                'play_in_matches_completed': 0,
                'play_in_complete': False,
                'main_bracket_exists': False,
                'ready_for_main_bracket': False
            }

    @staticmethod
    def advance_knockout_winners_dynamic():
        """
        Advanced version that updates play-in results and creates next rounds dynamically
        IMPROVED: Handle cases where there are no play-in matches and validate completed matches
        """
        # Step 1: Update play-in results in main bracket (only if play-in exists)
        play_in_matches = Match.query.filter_by(stage='knockout', round_number=0).all()
        if play_in_matches:
            print(f"DEBUG: Found {len(play_in_matches)} play-in matches, updating main bracket")
            GroupStageService._update_play_in_results_in_bracket()
        else:
            print(f"DEBUG: No play-in matches found, proceeding with main bracket advancement")
        
        # Step 2: Process completed rounds and create next rounds
        knockout_matches = Match.query.filter_by(stage='knockout').order_by(Match.round_number).all()
        
        if not knockout_matches:
            print(f"DEBUG: No knockout matches found at all")
            raise ValueError("No knockout matches found. Generate knockout stage first.")
        
        # Group by round
        rounds = {}
        for match in knockout_matches:
            if match.round_number not in rounds:
                rounds[match.round_number] = []
            rounds[match.round_number].append(match)
        
        print(f"DEBUG: Found rounds: {list(rounds.keys())}")
        
        # Check if there are any completed matches to advance from
        has_completed_matches = False
        rounds_processed = 0
        
        # Process each completed round
        for round_num in sorted(rounds.keys()):
            round_matches = rounds[round_num]
            
            # Check if round is complete
            all_completed = all(match.status == 'completed' for match in round_matches)
            
            print(f"DEBUG: Round {round_num}: {len(round_matches)} matches, all completed: {all_completed}")
            
            if all_completed:
                has_completed_matches = True
                
                # Process play-in round (round 0) differently
                if round_num == 0:
                    print(f"DEBUG: Processing completed play-in round")
                    # Play-in completed, winners should update round 1 matches
                    GroupStageService._update_play_in_results_in_bracket()
                    rounds_processed += 1
                else:
                    # Process main bracket rounds (round 1+)
                    # Check if next round exists
                    if round_num + 1 not in rounds:
                        # Create next round
                        print(f"DEBUG: Creating next round {round_num + 1} from completed round {round_num}")
                        GroupStageService._create_next_round_dynamic(round_matches, round_num + 1)
                        rounds_processed += 1
                    else:
                        # Update existing next round with winners
                        next_round_matches = rounds[round_num + 1]
                        print(f"DEBUG: Updating existing round {round_num + 1} with winners")
                        GroupStageService._update_next_round_with_winners(round_matches, next_round_matches)
                        rounds_processed += 1
        
        if not has_completed_matches:
            raise ValueError("No completed knockout matches found. Complete some matches before advancing winners.")
        
        if rounds_processed == 0:
            print(f"DEBUG: No rounds needed processing (all next rounds already exist and are populated)")
        
        db.session.commit()
        print(f"DEBUG: Finished advancing knockout winners ({rounds_processed} rounds processed)")

    @staticmethod
    def _update_play_in_results_in_bracket():
        """
        Update main bracket matches with play-in winners
        """
        # Get completed play-in matches
        play_in_matches = Match.query.filter_by(
            stage='knockout', 
            round_number=0, 
            status='completed'
        ).all()
        
        # Get main bracket round 1 matches that need play-in winners
        main_bracket_matches = Match.query.filter_by(
            stage='knockout', 
            round_number=1
        ).order_by(Match.id).all()
        
        play_in_winners = []
        for match in play_in_matches:
            if match.home_score > match.away_score:
                play_in_winners.append(match.home_team_id)
            elif match.away_score > match.home_score:
                play_in_winners.append(match.away_team_id)
            else:
                play_in_winners.append(random.choice([match.home_team_id, match.away_team_id]))
        
        # Update main bracket matches with winners
        winner_index = 0
        for match in main_bracket_matches:
            if match.home_team_id is None and winner_index < len(play_in_winners):
                match.home_team_id = play_in_winners[winner_index]
                winner_index += 1
            elif match.away_team_id is None and winner_index < len(play_in_winners):
                match.away_team_id = play_in_winners[winner_index]
                winner_index += 1

    @staticmethod
    def _create_next_round_dynamic(completed_matches, next_round_number):
        """
        Create next round dynamically based on completed matches
        IMPROVED: Better handling and matches semi-finals/finals logic
        """
        if len(completed_matches) < 1:
            print(f"DEBUG: No completed matches to create next round from")
            return  # Need at least 1 match to create next round
        
        winners = []
        for match in completed_matches:
            if match.home_score > match.away_score:
                winners.append(match.home_team_id)
            elif match.away_score > match.home_score:
                winners.append(match.away_team_id)
            else:
                winners.append(random.choice([match.home_team_id, match.away_team_id]))
        
        print(f"DEBUG: Creating next round {next_round_number} with {len(winners)} winners")
        
        # If only 1 winner, tournament is complete
        if len(winners) == 1:
            print(f"DEBUG: Tournament complete - only 1 winner remaining")
            return
        
        # Create matches for next round
        matches_needed = len(winners) // 2
        if matches_needed == 0:
            print(f"DEBUG: No matches needed for {len(winners)} winners")
            return
            
        round_name = GroupStageService.get_round_name(len(winners))
        
        # Calculate next match date
        last_match_date = max(match.date for match in completed_matches)
        next_date = last_match_date + timedelta(days=3)
        
        locations = ["Main Court", "Community Center", "Sports Complex", "School Gym", "City Arena"]
        
        print(f"DEBUG: Creating {matches_needed} matches for {round_name}")
        
        # Special handling for semi-finals (4 winners -> 2 matches)
        if len(winners) == 4 and matches_needed == 2:
            print(f"DEBUG: Creating semi-finals with 3rd place and final")
            
            # Create semi-final matches
            for i in range(matches_needed):
                if i * 2 + 1 < len(winners):
                    match = Match(
                        date=next_date,
                        location=random.choice(locations),
                        home_team_id=winners[i * 2],
                        away_team_id=winners[i * 2 + 1],
                        status='scheduled',
                        stage='knockout',
                        round_number=next_round_number,
                        match_day="Semi Finals",
                        is_knockout=True
                    )
                    db.session.add(match)
                    print(f"DEBUG: Created semi-final match {i+1}")
            
            # Create 3rd place match
            third_place_match = Match(
                date=next_date + timedelta(days=3),
                location=random.choice(locations),
                home_team_id=None,  # Will be populated when semi-finals complete
                away_team_id=None,  # Will be populated when semi-finals complete
                status='scheduled',
                stage='knockout',
                round_number=next_round_number + 1,
                match_day="3rd Place Match (Knockout Stage)",
                is_knockout=True,
                is_third_place=True
            )
            db.session.add(third_place_match)
            print(f"DEBUG: Created 3rd place match")
            
            # Create final match
            final_match = Match(
                date=next_date + timedelta(days=5),
                location=random.choice(locations),
                home_team_id=None,  # Will be populated when semi-finals complete
                away_team_id=None,  # Will be populated when semi-finals complete
                status='scheduled',
                stage='knockout',
                round_number=next_round_number + 2,
                match_day="Final (Knockout Stage)",
                is_knockout=True
            )
            db.session.add(final_match)
            print(f"DEBUG: Created final match")
            
        # For 2 winners, create final
        elif len(winners) == 2 and matches_needed == 1:
            print(f"DEBUG: Creating final match")
            match = Match(
                date=next_date,
                location=random.choice(locations),
                home_team_id=winners[0],
                away_team_id=winners[1],
                status='scheduled',
                stage='knockout',
                round_number=next_round_number,
                match_day="Final (Knockout Stage)",
                is_knockout=True
            )
            db.session.add(match)
            
        # For all other cases, create normal elimination matches
        else:
            print(f"DEBUG: Creating normal elimination round")
            for i in range(matches_needed):
                if i * 2 + 1 < len(winners):
                    match = Match(
                        date=next_date,
                        location=random.choice(locations),
                        home_team_id=winners[i * 2],
                        away_team_id=winners[i * 2 + 1],
                        status='scheduled',
                        stage='knockout',
                        round_number=next_round_number,
                        match_day=round_name,
                        is_knockout=True
                    )
                    db.session.add(match)
                    print(f"DEBUG: Created {round_name} match {i+1}")

    @staticmethod
    def _update_next_round_with_winners(completed_matches, next_round_matches):
        """
        Update existing next round matches with winners
        """
        winners = []
        for match in completed_matches:
            if match.home_score > match.away_score:
                winners.append(match.home_team_id)
            elif match.away_score > match.home_score:
                winners.append(match.away_team_id)
            else:
                winners.append(random.choice([match.home_team_id, match.away_team_id]))
        
        # Update next round matches with winners
        for i, next_match in enumerate(next_round_matches):
            if i * 2 < len(winners):
                if next_match.home_team_id is None:
                    next_match.home_team_id = winners[i * 2]
                elif next_match.away_team_id is None:
                    next_match.away_team_id = winners[i * 2]
            
            if i * 2 + 1 < len(winners):
                if next_match.away_team_id is None:
                    next_match.away_team_id = winners[i * 2 + 1]

    @staticmethod
    def get_round_name(num_teams: int) -> str:
        """Get the name of the round based on number of teams"""
        if num_teams == 2:
            return "Final (Knockout Stage)"
        elif num_teams == 4:
            return "Semi Finals (Knockout Stage)"
        elif num_teams == 8:
            return "Quarter Finals (Knockout Stage)"
        elif num_teams == 16:
            return "Round of 16 (Knockout Stage)"
        elif num_teams == 32:
            return "Round of 32 (Knockout Stage)"
        else:
            return f"Round of {num_teams} (Knockout Stage)"

    @staticmethod
    def create_new_group_with_teams(team_ids: List[int], tournament_id: int, group_name: str = None) -> Dict[str, Any]:
        """
        Create a new group with specified teams in a tournament.
        
        Args:
            team_ids: List of team IDs to add to the new group
            tournament_id: ID of the tournament
            group_name: Name of the group to create (optional, will be generated if not provided)
            
        Returns:
            Dict with creation results including success status and messages
        """
        try:
            from .models import Team, Tournament, Match
            from datetime import datetime, timedelta
            
            if not team_ids:
                return {
                    'success': False,
                    'message': 'No teams provided',
                    'created_group': False
                }
            
            # Get the tournament
            tournament = Tournament.query.get(tournament_id)
            if not tournament:
                return {
                    'success': False,
                    'message': f'Tournament with ID {tournament_id} not found',
                    'created_group': False
                }
            
            # Get all teams
            teams = Team.query.filter(Team.id.in_(team_ids)).all()
            if len(teams) != len(team_ids):
                return {
                    'success': False,
                    'message': 'Some team IDs are invalid',
                    'created_group': False
                }
            
            # Generate a group name if not provided
            if not group_name:
                # Find existing groups in this tournament
                from .models import Match
                existing_matches = Match.query.filter_by(tournament_id=tournament_id, stage='group').all()
                existing_group_names = set(match.group_name for match in existing_matches if match.group_name)
                
                # Generate a new group name
                if not existing_group_names:
                    group_name = "Group A"
                else:
                    # Try to find the next letter in sequence
                    existing_letters = [name.replace("Group ", "") for name in existing_group_names if name.startswith("Group ")]
                    if existing_letters:
                        # Sort letters and find next one
                        existing_letters.sort()
                        last_letter = existing_letters[-1]
                        if len(last_letter) == 1 and 'A' <= last_letter <= 'Z':
                            next_letter = chr(ord(last_letter) + 1)
                            if next_letter <= 'Z':
                                group_name = f"Group {next_letter}"
                            else:
                                group_name = f"Group {len(existing_group_names) + 1}"
                        else:
                            group_name = f"Group {len(existing_group_names) + 1}"
                    else:
                        group_name = f"Group {len(existing_group_names) + 1}"
            
            # Add teams to tournament if they're not already part of it
            added_teams = []
            for team in teams:
                if team not in tournament.teams:
                    tournament.teams.append(team)
                    added_teams.append(team)
            
            # Create placeholder matches for each team in the new group
            for team in teams:
                placeholder_match = Match(
                    date=datetime.now() + timedelta(days=1),
                    location="TBD",
                    home_team_id=team.id,
                    away_team_id=None,  # Placeholder, no opponent yet
                    status='scheduled',
                    stage='group',
                    group_name=group_name,
                    round_number=0,  # Placeholder round
                    tournament_id=tournament_id
                )
                db.session.add(placeholder_match)
            
            db.session.commit()
            
            # Log the group creation
            from .audit_service import AuditService
            AuditService.log_action(
                action='CREATE_NEW_GROUP_WITH_TEAMS',
                entity_type='Tournament',
                entity_id=tournament_id,
                details={
                    'tournament_name': tournament.name,
                    'group_name': group_name,
                    'teams_added': [team.name for team in added_teams],
                    'team_count': len(added_teams)
                }
            )
            
            team_names = [team.name for team in teams]
            return {
                'success': True,
                'message': f'Successfully created {group_name} with {len(teams)} teams: {", ".join(team_names)}',
                'created_group': True,
                'group_name': group_name,
                'teams_added': team_names
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': f'Error creating new group: {str(e)}',
                'created_group': False
            }