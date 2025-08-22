# tools/football_tools_fixed.py
import os
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional, Union
from langchain.tools import tool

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

@tool("Get team ID by team name")
def get_team_id(team_name: str) -> Dict[str, Any]:
    """Return best-matching team {id, name, country} for a team_name string."""
    data = _get("teams", {"search": team_name})
    results = data.get("response", [])
    if not results:
        return {"found": False, "query": team_name}
    t = results[0]
    return {
        "found": True,
        "id": t["team"]["id"],
        "name": t["team"]["name"],
        "country": t["team"].get("country"),
    }

@tool("Find fixture by team names and date")
def find_fixture(home_team_name: str, away_team_name: str, date_yyyy_mm_dd: str) -> Dict[str, Any]:
    """Given names + date, resolve fixture {fixture_id, kickoff, league} or missing."""
    # Get team data directly
    home_data = _get("teams", {"search": home_team_name})
    away_data = _get("teams", {"search": away_team_name})
    
    home_results = home_data.get("response", [])
    away_results = away_data.get("response", [])
    
    if not home_results:
        return {"found": False, "reason": "home_team_not_found", "query": home_team_name}
    if not away_results:
        return {"found": False, "reason": "away_team_not_found", "query": away_team_name}
        
    home = {"id": home_results[0]["team"]["id"], "name": home_results[0]["team"]["name"]}
    away = {"id": away_results[0]["team"]["id"], "name": away_results[0]["team"]["name"]}

    # Use h2h to narrow, then match by date
    h2h = _get("fixtures/headtohead", {"h2h": f'{home["id"]}-{away["id"]}'})
    target_date = datetime.strptime(date_yyyy_mm_dd, "%Y-%m-%d").date()
    candidates = []
    for item in h2h.get("response", []):
        dt = _to_dt(item["fixture"]["date"]).date()
        if dt == target_date:
            candidates.append(item)

    if not candidates:
        # As fallback, search by date and either team
        search = _get("fixtures", {"date": date_yyyy_mm_dd, "team": home["id"]})
        for item in search.get("response", []):
            ht = item["teams"]["home"]["id"]
            at = item["teams"]["away"]["id"]
            if {ht, at} == {home["id"], away["id"]}:
                candidates.append(item)

    if not candidates:
        return {"found": False, "reason": "fixture_not_found", "home": home, "away": away, "date": date_yyyy_mm_dd}

    f = candidates[0]
    return {
        "found": True,
        "fixture_id": f["fixture"]["id"],
        "kickoff": f["fixture"]["date"],
        "league": f["league"]["name"],
        "season": f["league"]["season"],
        "home_id": f["teams"]["home"]["id"],
        "away_id": f["teams"]["away"]["id"],
        "home_name": f["teams"]["home"]["name"],
        "away_name": f["teams"]["away"]["name"],
    }

@tool("Get recent matches for a team")
def recent_matches(team_name: str, before_date_yyyy_mm_dd: str, venue: str, limit: int = 3) -> Dict[str, Any]:
    """
    Return last `limit` completed matches for team_name before given date filtered by venue ('home'|'away').
    Each item: {date, opponent, venue, score, result}
    """
    # Get team data directly
    team_data = _get("teams", {"search": team_name})
    team_results = team_data.get("response", [])
    
    if not team_results:
        return {"found": False, "query": team_name}
        
    team = {"id": team_results[0]["team"]["id"], "name": team_results[0]["team"]["name"]}

    before_dt = datetime.strptime(before_date_yyyy_mm_dd, "%Y-%m-%d")
    # Pull a larger window and post-filter
    data = _get("fixtures", {"team": team["id"], "status": "FT"})
    items = []
    for fx in data.get("response", []):
        dt = _to_dt(fx["fixture"]["date"])
        if dt >= before_dt:
            continue
        is_home = fx["teams"]["home"]["id"] == team["id"]
        if venue == "home" and not is_home:
            continue
        if venue == "away" and is_home:
            continue
        # score + result
        hs = fx["goals"]["home"]
        as_ = fx["goals"]["away"]
        result = "W" if (hs > as_ and is_home) or (as_ > hs and not is_home) else ("D" if hs == as_ else "L")
        opponent = fx["teams"]["away"]["name"] if is_home else fx["teams"]["home"]["name"]
        items.append({
            "date": fx["fixture"]["date"],
            "opponent": opponent,
            "venue": "home" if is_home else "away",
            "score": f'{hs}-{as_}',
            "result": result
        })
    # sort newest first, take last `limit`
    items.sort(key=lambda x: x["date"], reverse=True)
    return {"found": True, "team": team, "matches": items[:limit]}

@tool("Get head-to-head match history")
def h2h_last(home_team_name: str, away_team_name: str, before_date_yyyy_mm_dd: str, limit: int = 3) -> Dict[str, Any]:
    """Return last `limit` completed head-to-head meetings before the date."""
    # Get team data directly
    home_data = _get("teams", {"search": home_team_name})
    away_data = _get("teams", {"search": away_team_name})
    
    home_results = home_data.get("response", [])
    away_results = away_data.get("response", [])
    
    if not home_results:
        return {"found": False, "reason": "home_team_not_found", "query": home_team_name}
    if not away_results:
        return {"found": False, "reason": "away_team_not_found", "query": away_team_name}
        
    home = {"id": home_results[0]["team"]["id"], "name": home_results[0]["team"]["name"]}
    away = {"id": away_results[0]["team"]["id"], "name": away_results[0]["team"]["name"]}

    data = _get("fixtures/headtohead", {"h2h": f'{home["id"]}-{away["id"]}'})
    before_dt = datetime.strptime(before_date_yyyy_mm_dd, "%Y-%m-%d")
    items = []
    for fx in data.get("response", []):
        dt = _to_dt(fx["fixture"]["date"])
        if dt >= before_dt:
            continue
        hs = fx["goals"]["home"]
        as_ = fx["goals"]["away"]
        items.append({
            "date": fx["fixture"]["date"],
            "home": fx["teams"]["home"]["name"],
            "away": fx["teams"]["away"]["name"],
            "score": f'{hs}-{as_}'
        })
    # newest first
    items.sort(key=lambda x: x["date"], reverse=True)
    return {"found": True, "matches": items[:limit]}

@tool("Get best 1X2 odds for a fixture")
def odds_1x2_best(fixture_id: int, bookmaker_id: Optional[int] = None) -> Dict[str, Any]:
    """
    Return best available 1X2 odds for fixture {home, draw, away} with bookmaker metadata.
    If bookmaker_id provided, picks from that bookmaker only.
    """
    data = _get("odds", {"fixture": fixture_id})
    best: Dict[str, Any] = {
        "home": None, "draw": None, "away": None, 
        "bookmaker_home": None, "bookmaker_draw": None, "bookmaker_away": None
    }
    for resp in data.get("response", []):
        for bmk in resp.get("bookmakers", []):
            if bookmaker_id and bmk["id"] != bookmaker_id:
                continue
            for bet in bmk.get("bets", []):
                # Look for 1X2 / Match Winner market
                if bet.get("name", "").lower() in ["match winner", "1x2", "1x2 - full time"]:
                    for val in bet.get("values", []):
                        label = val.get("value", "").lower()  # "Home", "Draw", "Away"
                        try:
                            odd = float(val.get("odd"))
                        except:
                            continue
                        if label == "home" and (best["home"] is None or odd > float(best["home"])):
                            best["home"] = odd; best["bookmaker_home"] = bmk["name"]
                        if label == "draw" and (best["draw"] is None or odd > float(best["draw"])):
                            best["draw"] = odd; best["bookmaker_draw"] = bmk["name"]
                        if label == "away" and (best["away"] is None or odd > float(best["away"])):
                            best["away"] = odd; best["bookmaker_away"] = bmk["name"]
    best["found"] = any(v is not None for k,v in best.items() if k in ["home","draw","away"])
    return best
