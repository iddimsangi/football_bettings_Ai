#!/usr/bin/env python3

import os
from dotenv import load_dotenv

load_dotenv()

from crewai import Agent, Task, Crew
from tools.football_tools_simple import (
    get_team_id, get_recent_matches, find_fixture, 
    get_h2h_last, get_odds_1x2, calculate
)

class SimpleBettingAgents:
    def __init__(self):
        pass
    
    def match_data_analyst(self):
        return Agent(
            role="Football Match Data Analyst",
            goal="Analyze team performance and match history to provide data-driven insights",
            backstory="""You are an expert football analyst with deep knowledge of team 
            statistics, player performance, and match dynamics. You excel at identifying 
            patterns in team performance and can predict likely outcomes based on historical data.""",
            verbose=True,
            allow_delegation=False
        )
    
    def odds_aggregator(self):
        return Agent(
            role="Betting Odds Aggregator", 
            goal="Collect and analyze betting odds from multiple sources to find value bets",
            backstory="""You are a professional odds analyst who understands betting markets, 
            line movements, and how to identify discrepancies between bookmakers. You can spot 
            value bets and calculate expected returns.""",
            verbose=True,
            allow_delegation=False
        )
    
    def betting_advisor(self):
        return Agent(
            role="Smart Betting Advisor",
            goal="Provide final betting recommendations based on analysis and odds",
            backstory="""You are an experienced betting consultant who combines statistical 
            analysis with market knowledge to provide profitable betting advice. You always 
            consider bankroll management and risk assessment.""",
            verbose=True,
            allow_delegation=False
        )

class SimpleBettingTasks:
    def __init__(self):
        pass
    
    def analyze_match_data_task(self, match_info):
        home_team = match_info["home"]
        away_team = match_info["away"]
        match_date = match_info.get("date", "TBD")
        
        return Task(
            description=f"""Analyze the upcoming match between {home_team} and {away_team} on {match_date}.
            
            Your analysis should include:
            1. Team identification and basic info for both teams
            2. Recent form and performance of both teams
            3. Head-to-head record between these teams
            4. Key strengths and weaknesses of each team
            5. Likely outcome prediction based on data
            
            Use these tools to gather data:
            - get_team_id() to find team information
            - get_recent_matches() to check recent form
            - get_h2h_last() to get head-to-head history
            
            Provide a comprehensive analysis of both teams and their likely performance.""",
            expected_output="""A detailed match analysis report including:
            - Team profiles and current form
            - Head-to-head statistics
            - Performance trends
            - Match prediction with reasoning""",
            agent=None  # Will be set when task is assigned
        )
    
    def collect_odds_task(self, match_info):
        home_team = match_info["home"]
        away_team = match_info["away"]
        
        return Task(
            description=f"""Collect and analyze betting odds for the match {home_team} vs {away_team}.
            
            Your tasks:
            1. Find the fixture ID for this specific match
            2. Gather 1X2 betting odds (Home win, Draw, Away win)
            3. Analyze the odds to identify potential value bets
            4. Calculate implied probabilities from the odds
            5. Compare odds with your match analysis expectations
            
            Use these tools:
            - find_fixture() to locate the specific match
            - get_odds_1x2() to get betting odds
            - calculate() for mathematical computations
            
            Provide odds analysis and value assessment.""",
            expected_output="""Betting odds analysis including:
            - Available 1X2 odds from bookmakers
            - Implied probabilities calculation
            - Value bet identification
            - Odds comparison and recommendations""",
            agent=None
        )
    
    def betting_recommendation_task(self, match_info):
        home_team = match_info["home"]
        away_team = match_info["away"]
        
        return Task(
            description=f"""Provide final betting recommendations for {home_team} vs {away_team}.
            
            Based on the match analysis and odds data from previous tasks:
            1. Synthesize all available information
            2. Identify the best betting opportunities
            3. Assess risk levels for each bet type
            4. Provide specific betting recommendations with stake suggestions
            5. Include bankroll management advice
            
            Consider factors like:
            - Value in the odds vs predicted outcomes
            - Risk/reward ratios
            - Confidence levels in predictions
            - Market efficiency
            
            Provide clear, actionable betting advice.""",
            expected_output="""Final betting recommendations including:
            - Recommended bets with reasoning
            - Stake suggestions and risk assessment
            - Alternative betting options
            - Overall confidence rating
            - Bankroll management advice""",
            agent=None
        )

def run_betting_analysis(matches):
    """Run the betting analysis crew for given matches"""
    print("🚀 Starting Football Betting Analysis...")
    
    # Initialize agents and tasks
    agents = SimpleBettingAgents()
    tasks = SimpleBettingTasks()
    
    results = []
    
    for match in matches:
        print(f"\n📊 Analyzing: {match['home']} vs {match['away']}")
        
        # Create agents
        analyst = agents.match_data_analyst()
        odds_agent = agents.odds_aggregator() 
        advisor = agents.betting_advisor()
        
        # Create tasks
        analysis_task = tasks.analyze_match_data_task(match)
        odds_task = tasks.collect_odds_task(match)
        recommendation_task = tasks.betting_recommendation_task(match)
        
        # Assign agents to tasks
        analysis_task.agent = analyst
        odds_task.agent = odds_agent
        recommendation_task.agent = advisor
        
        # Create crew
        crew = Crew(
            agents=[analyst, odds_agent, advisor],
            tasks=[analysis_task, odds_task, recommendation_task],
            verbose=True
        )
        
        try:
            # Execute analysis
            result = crew.kickoff()
            results.append({
                "match": match,
                "analysis": result
            })
            print(f"✅ Analysis completed for {match['home']} vs {match['away']}")
            
        except Exception as e:
            print(f"❌ Analysis failed for {match['home']} vs {match['away']}: {e}")
            results.append({
                "match": match,
                "error": str(e)
            })
    
    return results

if __name__ == "__main__":
    # Test matches
    test_matches = [
        {"home": "Arsenal", "away": "Chelsea", "date": "2025-08-25"},
        {"home": "Manchester United", "away": "Liverpool", "date": "2025-08-26"}
    ]
    
    print("Testing simple betting analysis system...")
    
    # First test the API functions work
    print("\n=== API Function Tests ===")
    print("Testing get_team_id:")
    print(get_team_id("Arsenal"))
    
    print("\nTesting get_recent_matches:")
    print(get_recent_matches("Arsenal", 3))
    
    print("\n=== Running Full Analysis ===")
    results = run_betting_analysis(test_matches)
    
    print(f"\n=== RESULTS SUMMARY ===")
    for result in results:
        match = result["match"]
        if "analysis" in result:
            print(f"✅ {match['home']} vs {match['away']}: Analysis completed")
        else:
            print(f"❌ {match['home']} vs {match['away']}: {result.get('error', 'Failed')}")
