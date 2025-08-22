# tools/football_tools_simple.py
import os
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
BASE = "https://v3.football.api-sports.io"

def _get(path: str, params: Dict[str, Any]) -> Dict[str, Any]:
    if not API_KEY:
        raise RuntimeError("Missing API_FOOTBALL_KEY in environment")
    r = requests.get(f"{BASE}/{path}", headers={"x-apisports-key": API_KEY}, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def _to_dt(dt_str: str) -> datetime:
    # API returns ISO8601; we normalize to UTC naive
    return datetime.fromisoformat(dt_str.replace("Z", "+00:00")).replace(tzinfo=None)

def get_team_id(team_name: str) -> str:
    """Get team ID by team name - returns best-matching team info"""
    data = _get("teams", {"search": team_name})
    response = data.get("response", [])
    if not response:
        return f"No teams found for '{team_name}'"
    
    teams = []
    for item in response:
        team = item["team"]
        teams.append({
            "id": team["id"],
            "name": team["name"],
            "country": team["country"],
            "founded": team["founded"],
            "logo": team["logo"]
        })
    
    if len(teams) == 1:
        team = teams[0]
        return f"Found team: {team['name']} (ID: {team['id']}) from {team['country']}, founded {team['founded']}"
    else:
        result = f"Found {len(teams)} teams:\n"
        for team in teams[:5]:  # Show top 5
            result += f"- {team['name']} (ID: {team['id']}) from {team['country']}\n"
        return result

def find_fixture(team1: str, team2: str, date: Optional[str] = None) -> str:
    """Find fixture between two teams"""
    # Get team IDs first
    team1_data = _get("teams", {"search": team1})["response"]
    team2_data = _get("teams", {"search": team2})["response"]
    
    if not team1_data or not team2_data:
        return f"Could not find one or both teams: {team1}, {team2}"
    
    team1_id = team1_data[0]["team"]["id"]
    team2_id = team2_data[0]["team"]["id"]
    
    params = {
        "team1": team1_id,
        "team2": team2_id,
        "season": "2024"
    }
    if date:
        params["date"] = date
    
    data = _get("fixtures", params)
    fixtures = data.get("response", [])
    
    if not fixtures:
        return f"No fixtures found between {team1} and {team2}"
    
    result = f"Fixtures between {team1} and {team2}:\n"
    for fixture in fixtures[:3]:  # Show top 3
        match_date = _to_dt(fixture["fixture"]["date"]).strftime("%Y-%m-%d %H:%M")
        venue = fixture["fixture"]["venue"]["name"]
        status = fixture["fixture"]["status"]["long"]
        result += f"- {match_date} at {venue} (Status: {status})\n"
    
    return result

def get_recent_matches(team_name: str, last: int = 5) -> str:
    """Get recent matches for a team"""
    # Get team ID first
    team_data = _get("teams", {"search": team_name})["response"]
    if not team_data:
        return f"Team '{team_name}' not found"
    
    team_id = team_data[0]["team"]["id"]
    team_actual_name = team_data[0]["team"]["name"]
    
    # Try different approaches to get matches
    try:
        # Try getting any fixtures for this team (upcoming or recent)
        data = _get("fixtures", {"team": team_id, "last": last})
        fixtures = data.get("response", [])
        
        if fixtures:
            result = f"Last {len(fixtures)} matches for {team_actual_name}:\n"
            for fixture in fixtures:
                match_date = _to_dt(fixture["fixture"]["date"]).strftime("%Y-%m-%d")
                home = fixture["teams"]["home"]["name"]
                away = fixture["teams"]["away"]["name"]
                home_score = fixture["goals"]["home"] or "?"
                away_score = fixture["goals"]["away"] or "?"
                status = fixture["fixture"]["status"]["short"]
                result += f"- {match_date}: {home} {home_score}-{away_score} {away} ({status})\n"
            return result
        
        # If no recent matches, try upcoming
        data = _get("fixtures", {"team": team_id, "next": last})
        fixtures = data.get("response", [])
        
        if fixtures:
            result = f"Next {len(fixtures)} matches for {team_actual_name}:\n"
            for fixture in fixtures:
                match_date = _to_dt(fixture["fixture"]["date"]).strftime("%Y-%m-%d %H:%M")
                home = fixture["teams"]["home"]["name"]
                away = fixture["teams"]["away"]["name"]
                venue = fixture["fixture"]["venue"]["name"] or "TBD"
                result += f"- {match_date}: {home} vs {away} at {venue}\n"
            return result
        
        return f"No recent or upcoming matches found for {team_actual_name}. This might be due to API limitations or off-season period."
        
    except Exception as e:
        return f"Error getting matches for {team_name}: {str(e)}"

def get_h2h_last(team1: str, team2: str, last: int = 5) -> str:
    """Get head-to-head last matches between two teams"""
    # Get team IDs
    team1_data = _get("teams", {"search": team1})["response"]
    team2_data = _get("teams", {"search": team2})["response"]
    
    if not team1_data or not team2_data:
        return f"Could not find one or both teams: {team1}, {team2}"
    
    team1_id = team1_data[0]["team"]["id"]
    team2_id = team2_data[0]["team"]["id"]
    
    data = _get("fixtures/headtohead", {
        "h2h": f"{team1_id}-{team2_id}",
        "last": last
    })
    
    fixtures = data.get("response", [])
    if not fixtures:
        return f"No head-to-head matches found between {team1} and {team2}"
    
    result = f"Last {len(fixtures)} H2H matches between {team1} and {team2}:\n"
    for fixture in fixtures:
        match_date = _to_dt(fixture["fixture"]["date"]).strftime("%Y-%m-%d")
        home = fixture["teams"]["home"]["name"]
        away = fixture["teams"]["away"]["name"]
        home_score = fixture["goals"]["home"]
        away_score = fixture["goals"]["away"]
        result += f"- {match_date}: {home} {home_score}-{away_score} {away}\n"
    
    return result

def get_odds_1x2(fixture_id: int) -> str:
    """Get 1X2 betting odds for a fixture"""
    try:
        data = _get("odds", {
            "fixture": fixture_id,
            "bet": "1"  # 1X2 odds
        })
        
        odds_data = data.get("response", [])
        if not odds_data:
            return f"No odds found for fixture {fixture_id}"
        
        result = f"1X2 Odds for fixture {fixture_id}:\n"
        for odds in odds_data[:3]:  # Show top 3 bookmakers
            bookmaker = odds["bookmakers"][0]["name"] if odds["bookmakers"] else "Unknown"
            bets = odds["bookmakers"][0]["bets"][0]["values"] if odds["bookmakers"] else []
            
            for bet in bets:
                result += f"- {bookmaker}: {bet['value']} = {bet['odd']}\n"
        
        return result
    except Exception as e:
        return f"Error getting odds: {str(e)}"

def calculate(expression: str) -> str:
    """Calculate mathematical expressions safely"""
    try:
        # Basic safety check - only allow numbers, operators, and parentheses
        allowed_chars = set('0123456789+-*/().% ')
        if not all(c in allowed_chars for c in expression):
            return "Error: Invalid characters in expression"
        
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error calculating: {str(e)}"
