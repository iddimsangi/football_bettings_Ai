#!/usr/bin/env python3
# main_working.py - Fixed version that works with our simple tools

from dotenv import load_dotenv
load_dotenv()

import json
from crewai import Agent, Task, Crew
from tools.football_tools_simple import (
    get_team_id, get_recent_matches, find_fixture, 
    get_h2h_last, get_odds_1x2, calculate
)

def get_user_matches():
    """Get match inputs from user"""
    print("## Football Betting Planner")
    print("---------------------------")
    print()
    
    matches = []
    for i in range(1, 4):
        while True:
            match_input = input(f"Enter match {i} as: Home Team vs Away Team | YYYY-MM-DD\n")
            try:
                if " | " not in match_input:
                    print("Invalid format. Use: Home Team vs Away Team | YYYY-MM-DD")
                    continue
                
                teams_part, date_part = match_input.split(" | ")
                if " vs " not in teams_part:
                    print("Invalid format. Use 'vs' between teams")
                    continue
                
                home_team, away_team = teams_part.split(" vs ")
                home_team = home_team.strip()
                away_team = away_team.strip()
                date = date_part.strip()
                
                matches.append({
                    "home": home_team,
                    "away": away_team, 
                    "date": date
                })
                break
            except Exception as e:
                print(f"Error parsing input: {e}. Please try again.")
    
    bookmaker_id = input("Preferred bookmaker id (optional, press Enter to skip): ").strip()
    return matches, bookmaker_id if bookmaker_id else None

def create_data_analyst():
    """Create match data analyst with embedded knowledge of available functions"""
    return Agent(
        role='Match Data Analyst',
        goal='Gather reliable team information and match data for betting analysis',
        backstory="""You are a meticulous football data analyst. You have access to these functions:
        
        - get_team_id(team_name): Returns team information including ID, name, country
        - find_fixture(team1, team2, date): Finds specific match fixtures  
        - get_recent_matches(team_name, last=5): Gets recent match results
        - get_h2h_last(team1, team2, last=5): Gets head-to-head match history
        
        Your job is to gather comprehensive data about teams and their recent performance.
        If you can't find data, clearly state what's missing and why.""",
        verbose=True,
        allow_delegation=False
    )

def create_odds_analyst():
    """Create odds analyst"""
    return Agent(
        role='Odds Aggregator',
        goal='Collect and analyze betting odds for matches',
        backstory="""You are an expert at analyzing betting markets. You have access to:
        
        - get_odds_1x2(fixture_id): Gets 1X2 betting odds for a match
        - calculate(expression): Performs mathematical calculations
        
        You can calculate implied probabilities and identify value in betting markets.""",
        verbose=True,
        allow_delegation=False
    )

def create_betting_advisor():
    """Create betting advisor"""
    return Agent(
        role='Betting Advisor', 
        goal='Provide data-driven betting recommendations with proper risk management',
        backstory="""You are a seasoned betting consultant who combines statistical analysis 
        with market knowledge. You have access to:
        
        - calculate(expression): For mathematical calculations
        
        You provide clear, reasoned betting advice while always emphasizing responsible gambling.""",
        verbose=True,
        allow_delegation=False
    )

def create_data_collection_task(matches):
    """Create task to collect match data"""
    matches_str = "\n".join([f"- {m['home']} vs {m['away']} on {m['date']}" for m in matches])
    
    return Task(
        description=f"""Collect comprehensive data for these matches:
{matches_str}

For each match, gather:
1. Team information using get_team_id() for both teams
2. Recent form using get_recent_matches() for both teams (last 5 matches)
3. Head-to-head history using get_h2h_last() for the teams
4. Try to find the specific fixture using find_fixture()

Present your findings in a clear, structured format with:
- Team profiles (names, IDs, countries)
- Recent form analysis for each team
- Head-to-head statistics
- Any missing data or limitations

Focus on providing actionable insights for betting analysis.""",
        expected_output="""Comprehensive match data report including:
- Team information and profiles
- Recent performance analysis
- Head-to-head statistics
- Data quality assessment""",
        agent=None  # Will be assigned
    )

def create_odds_collection_task():
    """Create task to collect betting odds"""
    return Task(
        description="""Based on the match data from the previous task, attempt to collect betting odds for the matches.

For any matches where fixture IDs were found:
1. Use get_odds_1x2(fixture_id) to get betting odds
2. Calculate implied probabilities using calculate()
3. Analyze the odds for value opportunities

If odds are not available or fixtures not found, clearly state this limitation.

Present odds data in a clear format with:
- Available 1X2 odds (Home/Draw/Away)
- Implied probabilities
- Value assessment""",
        expected_output="""Betting odds analysis including:
- Available 1X2 odds for each match
- Implied probability calculations
- Value betting opportunities
- Limitations and data availability""",
        agent=None
    )

def create_recommendation_task():
    """Create task for final betting recommendations"""
    return Task(
        description="""Based on the match analysis and odds data from previous tasks, provide final betting recommendations.

Analyze:
1. Team form and recent performance trends
2. Head-to-head records and patterns
3. Value in available betting odds
4. Risk assessment for each potential bet

Provide:
- Clear betting recommendations with reasoning
- Stake suggestions as percentage of bankroll
- Risk assessment (Low/Medium/High)
- Combined parlay analysis if applicable
- Proper disclaimers about responsible gambling

Focus on value betting and proper bankroll management.""",
        expected_output="""Final betting recommendations including:
- Specific bet recommendations with reasoning
- Stake suggestions and risk levels
- Combined parlay analysis
- Risk management advice
- Responsible gambling disclaimers""",
        agent=None
    )

def main():
    """Main execution function"""
    try:
        # Get user input
        matches, bookmaker_id = get_user_matches()
        
        # Create agents
        data_analyst = create_data_analyst()
        odds_analyst = create_odds_analyst() 
        betting_advisor = create_betting_advisor()
        
        # Create tasks
        data_task = create_data_collection_task(matches)
        odds_task = create_odds_collection_task()
        recommendation_task = create_recommendation_task()
        
        # Assign agents to tasks
        data_task.agent = data_analyst
        odds_task.agent = odds_analyst
        recommendation_task.agent = betting_advisor
        
        # Create and run crew
        crew = Crew(
            agents=[data_analyst, odds_analyst, betting_advisor],
            tasks=[data_task, odds_task, recommendation_task],
            verbose=True
        )
        
        # Execute analysis
        result = crew.kickoff()
        
        print("\n" + "="*50)
        print("## BETTING ANALYSIS COMPLETE")
        print("="*50)
        print(result)
        
        print("\n" + "="*50)
        print("## IMPORTANT DISCLAIMER")
        print("="*50)
        print("This analysis is for informational purposes only and does not constitute financial advice.")
        print("Sports betting involves risk. Only bet what you can afford to lose.")
        print("Always verify data independently and gamble responsibly.")
        
    except KeyboardInterrupt:
        print("\nAnalysis cancelled by user.")
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
