# crews/trip_planner/trip_tasks.py
from crewai import Task
from textwrap import dedent

DISCLAIMER = (
  "This output is for information only, not financial advice. "
  "Odds move, data can be incomplete, and past performance is not predictive. "
  "Always verify data and wager responsibly."
)

class BettingTasks:
  def collect_stats_task(self, agent, matches):
    return Task(
      description=dedent(f"""
        For each of the three matches, resolve team IDs, verify the fixture on the given date,
        then collect:
          - HOME TEAM: last 3 HOME matches BEFORE the match date (date, opponent, score, result W/D/L)
          - AWAY TEAM: last 3 AWAY matches BEFORE the match date (date, opponent, score, result W/D/L)
          - H2H: last 3 completed head-to-head matches BEFORE the match date (date, score, venue)

        Use the tools to call:
          - get_team_id(team_name)
          - find_fixture(home_team_name, away_team_name, date_yyyy_mm_dd)
          - recent_matches(team_name, before_date_yyyy_mm_dd, venue={{'home' or 'away'}}, limit=3)
          - h2h_last(home_team_name, away_team_name, before_date_yyyy_mm_dd, limit=3)

        If fixture or team is not found, mark that match as 'missing_data' with a short reason.

        Return STRICT JSON with this shape:
        {{
          "matches": [
            {{
              "home": "<name>", "away": "<name>", "date": "<YYYY-MM-DD>",
              "fixture_id": <int or null>,
              "home_form": [{{"date": "...", "opponent": "...", "venue": "home", "score": "x-y", "result":"W|D|L"}}],
              "away_form": [{{...}}], 
              "h2h": [{{"date":"...", "home":"...", "away":"...", "score":"x-y"}}],
              "status": "ok" | "missing_data",
              "missing_reason": "<optional reason>"
            }},
            ...
          ]
        }}
        Include no commentary.
      """),
      agent=agent,
      expected_output="STRICT JSON per schema with form and h2h for all 3 matches"
    )

  def collect_odds_task(self, agent, matches, market: str, bookmaker_id: int | None):
    return Task(
      description=dedent(f"""
        Given the previous task's JSON (accessible in context), for each match with status 'ok',
        fetch BEST available decimal odds for 1X2 (home/draw/away). If a bookmaker_id is provided,
        fetch from that bookmaker only.

        Use:
          - odds_1x2_best(fixture_id, bookmaker_id)

        Also compute implied probabilities (100/odds), rounded to one decimal place.

        Return STRICT JSON merged by index with this shape:
        {{
          "odds": [
            {{
              "fixture_id": <int>,
              "home_odds": <float or null>, "home_bookmaker": "<str or null>", "home_implied_pct": <float or null>,
              "draw_odds": <float or null>, "draw_bookmaker": "<str or null>", "draw_implied_pct": <float or null>,
              "away_odds": <float or null>, "away_bookmaker": "<str or null>", "away_implied_pct": <float or null>
            }},
            ...
          ]
        }}
        No prose.
      """),
      agent=agent,
      expected_output="STRICT JSON per schema with 1X2 odds and implied probabilities"
    )

  def advise_task(self, agent, matches):
    return Task(
      description=dedent(f"""
        You now have:
          - Stats JSON (forms & h2h) and Odds JSON from previous tasks (available in context).
        For each match:
          1) Build a transparent score:
             - Recent form points: W=3, D=1, L=0 using the three matches (home uses home_form; away uses away_form).
             - H2H tilt: +1 to the side that won more of the last 3; 0 if equal.
             - Home advantage: +0.5 to the home team.
          2) Recommend pick: the side with higher score; if close (<=0.5 diff), consider Draw if draw odds are >= 3.0; else lean to higher-value side.
          3) Attach reasoning (1–2 short sentences).
          4) For the recommended side, record the chosen **decimal odds**; if missing, mark "odds_unavailable".

        Compute **combined parlay odds** as the product of the three chosen legs' decimal odds (skip any with missing odds).
        Also show the number of legs included in that product.

        Output Markdown with:
        - A table for the 3 matches: Home vs Away (date), Scores (home_score, away_score), H2H summary line, Best Odds (H/D/A), **Pick** (bold) with reasoning.
        - A short “Risk Notes” bullet list (data quality, variance).
        - **Combined Odds** line: e.g., "Combined (3 legs): 5.84"
        - Final disclaimer: "{DISCLAIMER}"
      """),
      agent=agent,
      expected_output="Markdown report with per-match picks + combined odds + disclaimer"
    )
