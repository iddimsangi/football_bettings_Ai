# tools/crewai_tools_wrapper.py
from crewai.tools import BaseTool
from typing import Type, Any, Dict, Callable
from pydantic import BaseModel, Field

class LangChainToolWrapper(BaseTool):
    """Wrapper to make LangChain tools compatible with CrewAI"""
    
    langchain_tool: Any = Field(description="The LangChain tool to wrap")
    
    def __init__(self, langchain_tool: Any, **kwargs):
        super().__init__(
            name=langchain_tool.name,
            description=langchain_tool.description,
            **kwargs
        )
        self.langchain_tool = langchain_tool
    
    def _run(self, **kwargs) -> str:
        """Execute the LangChain tool"""
        try:
            # LangChain tools expect arguments as a single string or structured input
            if len(kwargs) == 1 and 'input' in kwargs:
                result = self.langchain_tool.run(kwargs['input'])
            else:
                # For multiple arguments, try to pass them directly
                result = self.langchain_tool.run(**kwargs)
            
            # Ensure we return a string
            if isinstance(result, dict):
                import json
                return json.dumps(result)
            return str(result)
        except Exception as e:
            return f"Error executing tool: {str(e)}"

def wrap_langchain_tool(langchain_tool) -> LangChainToolWrapper:
    """Helper function to wrap a LangChain tool for CrewAI"""
    return LangChainToolWrapper(langchain_tool=langchain_tool)
