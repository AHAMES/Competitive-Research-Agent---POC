from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
# from langchain.agents import AgentExecutor, create_tool_calling_agent
# from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import json
import os
from dotenv import load_dotenv
load_dotenv()


# ── LLM & Tools ───────────────────────────────────────────────────────────────
def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2,
        api_key=os.getenv("GROQ_API_KEY"),
    )

def get_search_tool():
    return TavilySearchResults(
        max_results=4,
        api_key=os.getenv("TAVILY_API_KEY"),
    )


# ── Step 1: Identify competitors ───────────────────────────────────────────────
def identify_competitors(company: str, num: int, llm, search) -> list[str]:
    """Use Tavily to find top competitors, then extract names with the LLM."""

    results = search.invoke(f"top competitors of {company} in 2024 2025")
    snippets = "\n".join([r["content"] for r in results])

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a competitive intelligence analyst. "
            "Given search results, extract exactly {num} competitor names. "
            "Return ONLY a JSON array of strings, e.g. [\"Notion\", \"Coda\", \"Confluence\"]. "
            "No explanation, no markdown, just the JSON array."
        )),
        ("human", "Company: {company}\n\nSearch results:\n{snippets}"),
    ])

    chain = prompt | llm | StrOutputParser()
    raw = chain.invoke({"company": company, "num": num, "snippets": snippets})

    # Safely parse the list
    try:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1].strip().lstrip("json").strip()
        competitors = json.loads(raw)
        return competitors[:num]
    except Exception:
        # Fallback: split lines if JSON fails
        lines = [l.strip().strip('"-,[]') for l in raw.splitlines() if l.strip()]
        return [l for l in lines if l][:num]


# ── Step 2: Research each competitor per dimension ────────────────────────────
def research_competitor(
    competitor: str,
    company: str,
    dimensions: list[str],
    llm,
    search,
) -> dict:
    """
    For a given competitor, run one Tavily search per dimension,
    then summarise findings with the LLM.
    Returns a dict: { dimension: "summary string" }
    """
    raw_findings = {}

    for dim in dimensions:
        query = f"{competitor} {dim.lower()} {company} competitor 2024 2025"
        results = search.invoke(query)
        snippets = "\n".join([r["content"] for r in results])
        raw_findings[dim] = snippets

    # Ask LLM to compress findings into a structured JSON object
    dims_str = "\n".join([f"- {d}" for d in dimensions])
    findings_str = "\n\n".join(
        [f"### {d}\n{raw_findings[d]}" for d in dimensions]
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a competitive intelligence analyst. "
            "Summarise the research findings for a competitor into a JSON object. "
            "Keys are the dimension names, values are concise 1-2 sentence summaries. "
            "Return ONLY valid JSON, no markdown, no explanation."
        )),
        ("human", (
            "Competitor: {competitor}\n"
            "Dimensions to summarise:\n{dims}\n\n"
            "Research findings:\n{findings}"
        )),
    ])

    chain = prompt | llm | StrOutputParser()
    raw = chain.invoke({
        "competitor": competitor,
        "dims": dims_str,
        "findings": findings_str,
    })

    try:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1].strip().lstrip("json").strip()
        return json.loads(raw)
    except Exception:
        # Return raw text under each dimension as fallback
        return {d: "Data unavailable." for d in dimensions}


# ── Step 3: Synthesise into narrative report ──────────────────────────────────
def synthesise_report(
    company: str,
    competitors: list[str],
    dimensions: list[str],
    data: dict,
) -> str:
    """
    Given the structured comparison data, produce a narrative summary
    highlighting key differentiators and strategic insights.
    """
    llm = get_llm()

    # Flatten data into a readable block
    data_str = ""
    for comp in competitors:
        data_str += f"\n### {comp}\n"
        for dim in dimensions:
            val = data.get(comp, {}).get(dim, "N/A")
            data_str += f"- {dim}: {val}\n"

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a strategic business analyst writing a competitive intelligence report. "
            "Write a clear, insightful narrative summary (3-5 paragraphs) that: "
            "1) Identifies the strongest competitor and why, "
            "2) Highlights the most important differentiators, "
            "3) Points out any opportunities or threats for {company}, "
            "4) Closes with a strategic recommendation. "
            "Use plain English. No bullet points. No markdown headers."
        )),
        ("human", (
            "Company being researched: {company}\n"
            "Competitors analysed: {competitors}\n\n"
            "Comparison data:\n{data}"
        )),
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "company": company,
        "competitors": ", ".join(competitors),
        "data": data_str,
    })


# ── Main entry point ──────────────────────────────────────────────────────────
def run_research_agent(
    company: str,
    dimensions: list[str],
    num_competitors: int = 3,
) -> dict:
    """
    Orchestrates the full research pipeline.
    Returns:
        {
            "competitors": [...],
            "dimensions": [...],
            "data": { "Competitor A": { "Dimension": "summary", ... }, ... },
            "narrative": "Full narrative report string"
        }
    """
    llm = get_llm()
    search = get_search_tool()

    # Step 1
    competitors = identify_competitors(company, num_competitors, llm, search)

    # Step 2 — loop over each competitor
    data = {}
    for comp in competitors:
        data[comp] = research_competitor(comp, company, dimensions, llm, search)

    # Step 3
    narrative = synthesise_report(company, competitors, dimensions, data)

    return {
        "competitors": competitors,
        "dimensions": dimensions,
        "data": data,
        "narrative": narrative,
    }