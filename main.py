# crews/trip_planner/main.py

print("⚠️  WARNING: This version (main.py) has CrewAI tool calling issues.")
print("   Agents will return placeholder data instead of real API results.")
print("")
print("✅ RECOMMENDED: Use 'python main_direct.py' for real football data")
print("🔧 ALTERNATIVE: Use 'python main_simple.py' for CrewAI-based analysis")
print("")
print("Continuing with original implementation...")
print("="*60)

from crewai import Crew
from textwrap import dedent
from dotenv import load_dotenv
load_dotenv()

from trip_agents import BettingAgents
from trip_tasks import BettingTasks

class BettingCrew:
  def __init__(self, matches: list, market: str = "1X2", bookmaker_id: str | None = None):
    """
    matches: list of dicts like:
      {"home": "Arsenal", "away": "Chelsea", "date": "2025-08-24"}
    market: only "1X2" supported in this template
    bookmaker_id: optional numeric string (API-FOOTBALL bookmaker id)
    """
    self.matches = matches
    self.market = market
    self.bookmaker_id = int(bookmaker_id) if bookmaker_id else None

  def run(self):
    agents = BettingAgents()
    tasks = BettingTasks()

    data_agent = agents.match_data_agent()
    odds_agent = agents.odds_agent()
    advisor_agent = agents.betting_advisor()

    stats_task = tasks.collect_stats_task(
      data_agent,
      self.matches
    )
    odds_task = tasks.collect_odds_task(
      odds_agent,
      self.matches,
      self.market,
      self.bookmaker_id
    )
    advise_task = tasks.advise_task(
      advisor_agent,
      self.matches
    )

    crew = Crew(
      agents=[data_agent, odds_agent, advisor_agent],
      tasks=[stats_task, odds_task, advise_task],
      verbose=True
    )

    result = crew.kickoff()
    return result

if __name__ == "__main__":
  print("## Football Betting Planner")
  print('---------------------------')

  def parse_line(i):
    line = input(dedent(f"""
      Enter match {i} as: Home Team vs Away Team | YYYY-MM-DD
    """)).strip()
    try:
      teams, date_str = [x.strip() for x in line.split("|")]
      home, away = [x.strip() for x in teams.split("vs")]
      return {"home": home, "away": away, "date": date_str}
    except Exception:
      raise SystemExit("Invalid format. Example: Arsenal vs Chelsea | 2025-08-24")

  m1 = parse_line(1)
  m2 = parse_line(2)
  m3 = parse_line(3)

  bookmaker_id = input("Preferred bookmaker id (optional, press Enter to skip): ").strip() or None

  crew = BettingCrew([m1, m2, m3], market="1X2", bookmaker_id=bookmaker_id)
  result = crew.run()

  print("\n\n###############################")
  print("## Betting Summary & Picks")
  print("###############################\n")
  print(result)
  
  print("\n" + "="*60)
  print("⚠️  NOTE: If you see placeholder data above (Team A vs Team B),")
  print("   this confirms the CrewAI tool calling issue.")
  print("✅ For real football data, use: python main_direct.py")
  print("="*60)
