# crews/trip_planner/trip_agents.py
from crewai import Agent

class BettingAgents:
  def match_data_agent(self):
    return Agent(
      role='Match Data Analyst',
      goal='Gather reliable team form (home/away) and head-to-head stats for each provided match',
      backstory="""A meticulous football data analyst focused on recent form and H2H relevance.
      You can access football data through simple function calls that return detailed information.
      
      Available functions:
      - get_team_id(team_name) - Find team ID and info
      - find_fixture(team1, team2, date) - Find specific match fixture  
      - get_recent_matches(team_name, last=5) - Get recent match results
      - get_h2h_last(team1, team2, last=5) - Get head-to-head history
      
      Always try to gather comprehensive data for accurate analysis.""",
      verbose=True,
      allow_delegation=False
    )

  def odds_agent(self):
    return Agent(
      role='Odds Aggregator',
      goal='Fetch best available 1X2 odds for each fixture and compute implied probabilities',
      backstory="""Expert at scanning bookmaker markets and normalizing odds.
      
      Available functions:
      - get_odds_1x2(fixture_id) - Get betting odds for a match
      - calculate(expression) - Perform mathematical calculations
      
      You excel at finding value in betting markets and calculating probabilities.""",
      verbose=True,
      allow_delegation=False
    )

  def betting_advisor(self):
    return Agent(
      role='Betting Advisor',
      goal=('Recommend a pick for each match using a simple, transparent heuristic '
            'that blends recent form, H2H, and home advantage against market odds; '
            'compute combined parlay odds.'),
      backstory="""Seasoned tipster who prioritizes reasoned picks, value awareness, and clear caveats.
      Never guarantees outcomes; suggests informational picks only.
      
      Available functions:
      - calculate(expression) - Perform mathematical calculations for odds and probabilities
      
      You combine statistical analysis with market knowledge to identify value bets while managing risk.""",
      verbose=True,
      allow_delegation=False
    )
