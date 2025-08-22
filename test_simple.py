#!/usr/bin/env python3

from dotenv import load_dotenv
load_dotenv()

from trip_agents import BettingAgents
from trip_tasks import BettingTasks
from crewai import Crew

# Test with simple valid data
matches = [
    {"home": "Arsenal", "away": "Chelsea", "date": "2025-08-22"}
]

def test_simple():
    agents = BettingAgents()
    tasks = BettingTasks()

    data_agent = agents.match_data_agent()
    
    stats_task = tasks.collect_stats_task(data_agent, matches)
    
    crew = Crew(
        agents=[data_agent],
        tasks=[stats_task],
        verbose=True
    )
    
    result = crew.kickoff()
    return result

if __name__ == "__main__":
    print("Testing with simple data...")
    result = test_simple()
    print("Result:", result)
