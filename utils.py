import os
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults

from dotenv import load_dotenv
load_dotenv()

def get_llm(temperature: float = 0.2) -> ChatGroq:
    """Initialise and return the Groq LLM."""
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=temperature,
        api_key=os.getenv("GROQ_API_KEY"),
    )


def get_search_tool(max_results: int = 4) -> TavilySearchResults:
    """Initialise and return the Tavily search tool."""
    return TavilySearchResults(
        max_results=max_results,
        api_key=os.getenv("TAVILY_API_KEY"),
    )