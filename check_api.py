#!/usr/bin/env python3

import os
from dotenv import load_dotenv

load_dotenv()

from tools.football_tools_simple import _get

def check_api_status():
    print("Checking API status and available data...")
    
    # Check general API status
    try:
        # Check today's fixtures
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        
        print(f"1. Checking fixtures for today ({today}):")
        fixtures_today = _get("fixtures", {"date": today})
        print(f"   Found {len(fixtures_today.get('response', []))} fixtures today")
        
        print(f"\n2. Checking this week's fixtures:")
        fixtures_week = _get("fixtures", {"next": 10})
        print(f"   Found {len(fixtures_week.get('response', []))} upcoming fixtures")
        
        print(f"\n3. Checking Arsenal specific data:")
        arsenal_id = 42
        arsenal_fixtures = _get("fixtures", {"team": arsenal_id, "next": 5})
        print(f"   Found {len(arsenal_fixtures.get('response', []))} upcoming Arsenal fixtures")
        
        if arsenal_fixtures.get('response'):
            for fixture in arsenal_fixtures['response'][:3]:
                date = fixture['fixture']['date'][:10]
                home = fixture['teams']['home']['name']
                away = fixture['teams']['away']['name']
                print(f"   - {date}: {home} vs {away}")
        
        print(f"\n4. Checking API limits:")
        headers = fixtures_today.get('paging', {})
        print(f"   Current page: {headers.get('current', 'Unknown')}")
        print(f"   Total pages: {headers.get('total', 'Unknown')}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_api_status()
