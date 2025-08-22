#!/usr/bin/env python3

import os
from dotenv import load_dotenv

load_dotenv()

from tools.football_tools_simple import _get

def check_arsenal_seasons():
    print("Checking Arsenal data availability...")
    
    # Arsenal ID is 42
    arsenal_id = 42
    
    # Check what seasons have data
    for season in range(2020, 2025):
        try:
            data = _get("fixtures", {
                "team": arsenal_id,
                "season": str(season),
                "last": 5
            })
            
            fixtures = data.get("response", [])
            print(f"Season {season}: {len(fixtures)} recent matches found")
            
            if fixtures:
                print(f"  Latest match: {fixtures[0]['fixture']['date']}")
                
        except Exception as e:
            print(f"Season {season}: Error - {e}")

if __name__ == "__main__":
    check_arsenal_seasons()
