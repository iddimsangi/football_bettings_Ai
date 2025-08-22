#!/usr/bin/env python3

import os
from dotenv import load_dotenv

load_dotenv()

from tools.football_tools_simple import get_team_id, get_recent_matches

def test_simple_functions():
    print("=== Testing Football API Functions Directly ===")
    
    print("\n1. Getting Arsenal team ID:")
    arsenal_info = get_team_id("Arsenal")
    print(arsenal_info)
    
    print("\n2. Getting Arsenal recent matches:")
    recent_matches = get_recent_matches("Arsenal", 3)
    print(recent_matches)
    
    print("\n3. Getting Manchester United team info:")
    man_utd_info = get_team_id("Manchester United")
    print(man_utd_info)
    
    return True

if __name__ == "__main__":
    try:
        test_simple_functions()
        print("\n✅ All tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
