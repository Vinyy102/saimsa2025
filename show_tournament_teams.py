#!/usr/bin/env python3
"""
Script to show teams for specific tournaments.
"""

import psycopg2

def show_tournament_teams():
    """Show teams for specific tournaments"""
    print("Showing teams for specific tournaments...")
    print("=" * 50)
    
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
        
        # Get all tournaments
        cursor.execute("SELECT id, name FROM tournaments ORDER BY id")
        tournaments = cursor.fetchall()
        
        for tournament_id, tournament_name in tournaments:
            print(f"\nTeams in '{tournament_name}' (ID: {tournament_id}):")
            print("-" * 40)
            
            # Get all teams for this tournament
            cursor.execute("""
                SELECT tm.id, tm.municipality, tm.country
                FROM teams tm
                JOIN tournament_teams tt ON tm.id = tt.team_id
                WHERE tt.tournament_id = %s
                ORDER BY tm.municipality
            """, (tournament_id,))
            
            teams = cursor.fetchall()
            if teams:
                for team_id, municipality, country in teams:
                    print(f"  {municipality}, {country} (ID: {team_id})")
            else:
                print("  No teams found for this tournament")
        
        conn.close()
        print("\nTournament teams display completed!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PostgreSQL is running and the database is accessible.")

if __name__ == "__main__":
    show_tournament_teams()