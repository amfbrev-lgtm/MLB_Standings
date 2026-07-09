import requests
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DB_CONFIG = {
    'dbname': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'port': os.getenv('DB_PORT')
}

def fetch_al_east_standings(season: int = 2026):
    """Fetch AL East standings - robust version"""
    try:
        url = "https://statsapi.mlb.com/api/v1/standings"
        params = {
            'leagueId': 103,
            'season': season,
            'standingsTypes': 'regularSeason'
        }
        
        print(f"🔍 Fetching AL East standings for season {season}...")
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        # More robust search for AL East
        al_east = None
        print("   Searching for divisions...")
        
        for record in data.get('records', []):
            if not isinstance(record, dict):
                continue
                
            division = record.get('division', {})
            division_id = division.get('id')
            division_name = division.get('name')
            
            print(f"     Found division ID: {division_id} | Name: {division_name}")
            
            # Check by division ID (201 = AL East) or name
            if division_id == 201:
                al_east = record.get('teamRecords', [])
                print(f"   ✅ Found AL East! ({len(al_east)} teams)")
                break
        
        if not al_east:
            raise ValueError(f"Could not find AL East for season {season}")
        
        # Parse teams
        standings = []
        for team in al_east:
            if not isinstance(team, dict):
                continue

            team_info = team.get('team', {})

    
                
            standings.append({
                'team_name': team_info.get('name', 'Unknown'),
                'team_abbrev': team_info.get('abbreviation'),
                'wins': team.get('wins', 0),
                'losses': team.get('losses', 0),
                'pct': float(team['leagueRecord']['pct']),
                'season': season
            })
        
        print(f"✅ Successfully fetched {len(standings)} AL East teams")
        return standings
        
    except Exception as e:
        print(f"❌ Error fetching standings: {e}")
        raise


def update_database(standings):
    """Update standings in the database"""
    if not standings:
        print("No standings data to update")
        return
    
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    try:
        cur.execute("DELETE FROM al_east_standings WHERE season = %s", 
                    (standings[0]['season'],))
        
        insert_query = """
            INSERT INTO al_east_standings 
            (team_name, team_abbrev, wins, losses, pct, last_updated, season)
            VALUES %s
        """
        
        values = [
            (
                s['team_name'], s['team_abbrev'], s['wins'], s['losses'],
                s['pct'], datetime.now(), s['season']
                
            )
            for s in standings
        ]
        
        execute_values(cur, insert_query, values)
        conn.commit()
        print(f"✅ Successfully updated {len(standings)} teams in the database!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Database error: {e}")
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    try:
        standings = fetch_al_east_standings(2026)
        update_database(standings)
    except Exception as e:
        print(f"❌ Overall error: {e}")