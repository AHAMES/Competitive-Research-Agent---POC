import os
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults

from dotenv import load_dotenv

try:
    load_dotenv()
except:
    pass

def get_llm(temperature: float = 0.2) -> ChatGroq:
    """Initialise and return the Groq LLM."""
    try:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            api_key=os.getenv("GROQ_API_KEY"),
        )
    except:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            api_key=os.environ["GROQ_API_KEY"]
        )
    return llm


def get_search_tool(max_results: int = 4) -> TavilySearchResults:
    """Initialise and return the Tavily search tool."""
    try:
        search = TavilySearchResults(
            max_results=max_results,
            api_key=os.getenv("TAVILY_API_KEY"),
        )
    except:
        search = TavilySearchResults(
            max_results=max_results,
            api_key=os.environ["TAVILY_API_KEY"],
        )
    return search
