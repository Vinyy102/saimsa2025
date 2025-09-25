from app import create_app
from app.models import Match, Team, Tournament
from app.services.knockout_service import KnockoutService

app = create_app()

with app.app_context():
    # Check existing matches
    matches = Match.query.all()
    print(f"Total matches: {len(matches)}")
    
    # Check match stages
    stages = {}
    for match in matches:
        stage = match.stage if match.stage else "None"
        stages[stage] = stages.get(stage, 0) + 1
    
    print(f"Match stages: {stages}")
    
    # Check if we have any tournaments
    tournaments = Tournament.query.all()
    print(f"Total tournaments: {len(tournaments)}")
    
    if tournaments:
        tournament = tournaments[0]
        print(f"First tournament: {tournament.name} (ID: {tournament.id})")
        
        # Check teams in tournament
        teams = Team.query.filter_by(sport_id=tournament.sport_id).all()
        print(f"Teams in sport: {len(teams)}")
        
        if len(teams) >= 4:
            # Create a test bracket with first 4 teams
            team_ids = [team.id for team in teams[:4]]
            print(f"Creating bracket with teams: {team_ids}")
            
            # Try to create main bracket
            try:
                result = KnockoutService.create_main_bracket_for_tournament(
                    team_ids, 
                    tournament_id=tournament.id
                )
                print(f"Bracket created: {result}")
                
                # Check created matches
                bracket_matches = Match.query.filter_by(
                    stage='main_bracket',
                    tournament_id=tournament.id
                ).all()
                print(f"Created {len(bracket_matches)} bracket matches")
                
                for match in bracket_matches:
                    print(f"  Match {match.id}: Round {match.round_number}, Position {match.bracket_position}")
                    
            except Exception as e:
                print(f"Error creating bracket: {e}")
        else:
            print("Not enough teams to create bracket")
    else:
        print("No tournaments found")