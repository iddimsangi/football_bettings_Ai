#!/usr/bin/env python3

from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, Task, Crew, LLM
from tools.football_tools_crewai import GetTeamIdTool

# Configure Ollama LLM
llm = LLM(model="ollama/llama3", base_url="http://localhost:11434")

def test_minimal_crew():
    print("Testing minimal crew...")
    
    try:
        # Create a simple agent with just one tool
        agent = Agent(
            role="Test Agent",
            goal="Test the tool",
            backstory="I am testing the football tool",
            tools=[GetTeamIdTool()],
            llm=llm,
            verbose=True,
            allow_delegation=False
        )
        
        # Create a simple task
        task = Task(
            description="Use get_team_id tool to find Arsenal team information",
            expected_output="Team information for Arsenal",
            agent=agent
        )
        
        # Create and run crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True
        )
        
        result = crew.kickoff()
        print(f"Crew result: {result}")
        return True
        
    except Exception as e:
        print(f"Minimal crew test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_minimal_crew()
