#!/usr/bin/env python3
"""
Script to set up sample data to demonstrate the relationships.
"""

import psycopg2

def setup_sample_data():
    """Set up sample data to demonstrate the relationships"""
    print("Setting up sample data to demonstrate the relationships...")
    print("=" * 60)
    
    try:
        # Connect to PostgreSQL database
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="saimsa_db",
            user="saimsa_user",
            password="saimsa_pass"
        )
        
        cursor = conn.cursor()
        
        # Get a sport to use for testing (SOCCER)
        cursor.execute("SELECT id, name FROM sports WHERE name = 'SOCCER'")
        sport_result = cursor.fetchone()
        
        if sport_result:
            sport_id, sport_name = sport_result
            print(f"Using sport: {sport_name} (ID: {sport_id})")
            
            # Create sample tournaments
            tournaments_data = [
                ("Soccer Championship 2025", sport_id),
                ("Soccer Cup 2025", sport_id)
            ]
            
            tournament_ids = []
            for name, sport_id in tournaments_data:
                cursor.execute("INSERT INTO tournaments (name, sport_id) VALUES (%s, %s)", 
                              (name, sport_id))
                cursor.execute("SELECT id FROM tournaments WHERE name = %s", (name,))
                tournament_result = cursor.fetchone()
                if tournament_result:
                    tournament_ids.append(tournament_result[0])
                    print(f"Created tournament: {name} (ID: {tournament_result[0]})")
            
            # Create sample teams
            teams_data = [
                ("Johannesburg", "South Africa", sport_id),
                ("Cape Town", "South Africa", sport_id),
                ("Durban", "South Africa", sport_id),
                ("Pretoria", "South Africa", sport_id),
                ("Port Elizabeth", "South Africa", sport_id)
            ]
            
            team_ids = []
            for municipality, country, sport_id in teams_data:
                cursor.execute("INSERT INTO teams (municipality, country, sport_id) VALUES (%s, %s, %s)", 
                              (municipality, country, sport_id))
                cursor.execute("SELECT id FROM teams WHERE municipality = %s", (municipality,))
                team_result = cursor.fetchone()
                if team_result:
                    team_ids.append(team_result[0])
                    print(f"Created team: {municipality} (ID: {team_result[0]})")
            
            # Link teams to tournaments (first 3 teams to first tournament, all teams to second tournament)
            if len(tournament_ids) >= 2 and len(team_ids) >= 5:
                # Link first 3 teams to first tournament
                for i in range(3):
                    cursor.execute("INSERT INTO tournament_teams (tournament_id, team_id) VALUES (%s, %s)", 
                                  (tournament_ids[0], team_ids[i]))
                
                # Link all teams to second tournament
                for team_id in team_ids:
                    cursor.execute("INSERT INTO tournament_teams (tournament_id, team_id) VALUES (%s, %s)", 
                                  (tournament_ids[1], team_id))
                
                conn.commit()
                print(f"✓ Linked teams to tournaments")
                print(f"  - Tournament {tournament_ids[0]} has 3 teams")
                print(f"  - Tournament {tournament_ids[1]} has {len(team_ids)} teams")
            
            print("\nSample data setup completed successfully!")
        else:
            print("Soccer sport not found in database")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    setup_sample_data()