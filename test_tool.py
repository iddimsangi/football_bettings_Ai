#!/usr/bin/env python3

from dotenv import load_dotenv
load_dotenv()

from tools.football_tools_crewai import GetTeamIdTool

def test_crewai_tool():
    print("Testing CrewAI tool directly...")
    
    try:
        tool = GetTeamIdTool()
        result = tool._run("Arsenal")
        print(f"Tool result: {result}")
        print("Tool test successful!")
        return True
    except Exception as e:
        print(f"Tool test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_crewai_tool()
