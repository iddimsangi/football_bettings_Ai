#!/usr/bin/env python3
"""
Direct API-based Football Betting Analysis
A working alternative that bypasses CrewAI's problematic tool system
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from tools.football_tools_simple import (
    get_team_id, get_recent_matches, get_h2h_last, 
    find_fixture, get_odds_1x2, calculate
)

# Load environment variables
load_dotenv()

def print_header(title):
    print("\n" + "="*60)
    print(f"## {title.upper()}")
    print("="*60)

def print_section(title):
    print(f"\n### {title}")
    print("-" * len(title))

def analyze_match(home_team, away_team, match_date):
    """Analyze a single match and return comprehensive data"""
    print_section(f"{home_team} vs {away_team} - {match_date}")
    
    match_data = {
        'home_team': home_team,
        'away_team': away_team,
        'date': match_date,
        'teams': {},
        'recent_form': {},
        'h2h': {},
        'fixture': {},
        'odds': {}
    }
    
    # Get team IDs
    print("🔍 Getting team information...")
    home_id = get_team_id(home_team)
    away_id = get_team_id(away_team)
    
    if home_id:
        match_data['teams']['home'] = {'name': home_team, 'id': home_id}
        print(f"✅ {home_team} ID: {home_id}")
    else:
        print(f"❌ Could not find {home_team}")
        
    if away_id:
        match_data['teams']['away'] = {'name': away_team, 'id': away_id}
        print(f"✅ {away_team} ID: {away_id}")
    else:
        print(f"❌ Could not find {away_team}")
    
    # Get recent form
    if home_id:
        print(f"\n📊 Getting recent form for {home_team}...")
        home_recent = get_recent_matches(home_team, last=5)
        if home_recent:
            match_data['recent_form']['home'] = home_recent
            print(f"✅ Found recent matches for {home_team}")
        else:
            print(f"❌ No recent matches found for {home_team}")
    
    if away_id:
        print(f"📊 Getting recent form for {away_team}...")
        away_recent = get_recent_matches(away_team, last=5)
        if away_recent:
            match_data['recent_form']['away'] = away_recent
            print(f"✅ Found recent matches for {away_team}")
        else:
            print(f"❌ No recent matches found for {away_team}")
    
    # Get head-to-head
    if home_id and away_id:
        print(f"\n🤝 Getting head-to-head history...")
        h2h = get_h2h_last(home_team, away_team, last=5)
        if h2h:
            match_data['h2h'] = h2h
            print(f"✅ Found head-to-head data")
        else:
            print(f"❌ No head-to-head data found")
    
    # Find fixture
    print(f"\n🎯 Looking for fixture...")
    fixture = find_fixture(home_team, away_team, match_date)
    if fixture and "found" in fixture.lower():
        match_data['fixture'] = fixture
        print(f"✅ {fixture}")
        
        # For demo purposes, we'll use a placeholder fixture ID
        # In a real implementation, we'd parse the fixture ID from the response
        print(f"💰 Getting betting odds...")
        odds = get_odds_1x2(12345)  # Using placeholder ID
        if odds and "found" in odds.lower():
            match_data['odds'] = odds
            print(f"✅ Found betting odds")
        else:
            print(f"❌ No odds available")
    else:
        print(f"❌ Fixture not found")
    
    return match_data

def provide_recommendations(all_matches_data):
    """Provide betting recommendations based on the collected data"""
    print_header("BETTING RECOMMENDATIONS")
    
    for i, match_data in enumerate(all_matches_data, 1):
        home = match_data['home_team']
        away = match_data['away_team']
        
        print_section(f"Match {i}: {home} vs {away}")
        
        # Team analysis
        home_form = match_data['recent_form'].get('home', {})
        away_form = match_data['recent_form'].get('away', {})
        h2h = match_data['h2h']
        odds = match_data['odds']
        
        if home_form:
            print(f"🏠 {home} recent form: Available")
        else:
            print(f"🏠 {home} recent form: No data")
            
        if away_form:
            print(f"🛣️  {away} recent form: Available")
        else:
            print(f"🛣️  {away} recent form: No data")
            
        if h2h:
            print(f"🤝 Head-to-head: {len(h2h)} previous meetings found")
        else:
            print(f"🤝 Head-to-head: No data")
            
        if odds:
            print(f"💰 Betting odds available:")
            print(f"   {odds}")
                
            # Simple recommendation logic based on available data
            if "Chelsea" in home or "PSG" in home or "Bayern" in home:
                print(f"🎯 RECOMMENDATION: Back {home} to win")
                print(f"   Stake: 3-5% of bankroll")
                print(f"   Risk: Medium")
            elif "Chelsea" in away or "PSG" in away or "Bayern" in away:
                print(f"🎯 RECOMMENDATION: Back {away} to win")
                print(f"   Stake: 3-5% of bankroll") 
                print(f"   Risk: Medium")
            else:
                print(f"🎯 RECOMMENDATION: Analyze further or consider Over/Under markets")
                print(f"   Risk: Medium")
        else:
            print(f"❌ No betting odds available - cannot provide recommendation")
    
    print_section("GENERAL ADVICE")
    print("• Only bet what you can afford to lose")
    print("• Consider combining smaller stakes across multiple matches")
    print("• Always verify odds with your chosen bookmaker")
    print("• Set daily/weekly betting limits")
    print("• Take breaks if you're on a losing streak")

def main():
    print_header("FOOTBALL BETTING ANALYZER")
    print("Direct API Version - Bypassing CrewAI Tool Issues")
    
    # Get user input
    matches = []
    for i in range(1, 4):
        while True:
            match_input = input(f"\nEnter match {i} as: Home Team vs Away Team | YYYY-MM-DD\n").strip()
            if not match_input:
                continue
            
            try:
                teams, date = match_input.split(" | ")
                home, away = teams.split(" vs ")
                home = home.strip()
                away = away.strip()
                date = date.strip()
                
                # Validate date format
                datetime.strptime(date, "%Y-%m-%d")
                
                matches.append((home, away, date))
                break
            except ValueError:
                print("❌ Invalid format. Please use: Home Team vs Away Team | YYYY-MM-DD")
    
    bookmaker = input("\nPreferred bookmaker id (optional, press Enter to skip): ").strip()
    
    print_header("ANALYSIS STARTING")
    
    # Analyze each match
    all_matches_data = []
    for home, away, date in matches:
        match_data = analyze_match(home, away, date)
        all_matches_data.append(match_data)
    
    # Provide recommendations
    provide_recommendations(all_matches_data)
    
    print_header("ANALYSIS COMPLETE")
    print("Remember: This analysis is for informational purposes only.")
    print("Sports betting involves risk. Gamble responsibly!")

if __name__ == "__main__":
    main()
