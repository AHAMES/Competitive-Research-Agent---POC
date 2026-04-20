import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ── Input classification ───────────────────────────────────────────────────────
def classify_input(company: str, llm) -> dict:
    """
    Determine whether the input is a standalone product or a full company suite.

    Returns:
        {
            "type": "standalone_product" | "company_suite",
            "search_label": str,   # how to phrase searches e.g. "design tool" or "creative software suite"
            "rationale": str       # short explanation for transparency
        }
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a competitive intelligence analyst. "
            "Classify the given input as either:\n"
            "- 'standalone_product': a focused single-purpose tool (e.g. Figma, Slack, Notion)\n"
            "- 'company_suite': a company offering multiple products or a broad platform (e.g. Adobe, Microsoft, Salesforce)\n\n"
            "Return ONLY a JSON object with three keys:\n"
            "  'type': one of the two values above\n"
            "  'search_label': a short phrase describing what to search for "
            "(e.g. 'collaborative design tool' or 'creative software suite')\n"
            "  'rationale': one sentence explaining your classification\n"
            "No markdown, no explanation outside the JSON."
        )),
        ("human", "Input: {company}"),
    ])

    chain = prompt | llm | StrOutputParser()
    raw = chain.invoke({"company": company})

    try:
        raw = raw.strip().lstrip("```json").rstrip("```").strip()
        return json.loads(raw)
    except Exception:
        # Safe fallback
        return {
            "type": "standalone_product",
            "search_label": company,
            "rationale": "Could not classify — defaulting to standalone product.",
        }


# ── Competitor identification ──────────────────────────────────────────────────
def identify_competitors(
    company: str,
    classification: dict,
    num: int,
    llm,
    search,
) -> list[str]:
    """
    Search for competitors using a query shaped by the classification result.
    Returns a list of competitor names.
    """
    search_label = classification["search_label"]
    input_type = classification["type"]

    if input_type == "standalone_product":
        query = f"best alternatives to {company} {search_label} 2024 2025"
    else:
        query = f"top competitors to {company} {search_label} full suite 2024 2025"

    results = search.invoke(query)
    snippets = "\n".join([r["content"] for r in results])

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a competitive intelligence analyst. "
            "Extract exactly {num} competitor names from the search results. "
            "If the input is a standalone product, return competing products (not parent companies). "
            "If it's a company suite, return competing companies or suites. "
            "Return ONLY a JSON array of strings. No explanation, no markdown."
        )),
        ("human", (
            "Input: {company} (type: {input_type})\n\n"
            "Search results:\n{snippets}"
        )),
    ])

    chain = prompt | llm | StrOutputParser()
    raw = chain.invoke({
        "company": company,
        "num": num,
        "input_type": input_type,
        "snippets": snippets,
    })

    try:
        raw = raw.strip().lstrip("```json").rstrip("```").strip()
        competitors = json.loads(raw)
        return competitors[:num]
    except Exception:
        lines = [l.strip().strip('"-,[]') for l in raw.splitlines() if l.strip()]
        return [l for l in lines if l][:num]


# ── Per-competitor research ────────────────────────────────────────────────────
DIMENSION_PROMPTS = {
    "Pricing & plans": (
        "Extract the exact pricing. Return a single concise value like "
        "'$12/month or $96/year' or 'Free with paid plans from $8/user/month' or 'Between $5/month to $20/month depending on plan'.  "
        "Do NOT write sentences. If multiple numbers are given, provide a range, else If unclear, return 'Not publicly listed'."
    ),
    "Key features": (
        "List 3-5 key features as a short comma-separated list. "
        "e.g. 'Real-time collaboration, version history, plugin ecosystem'. "
        "No full sentences."
    ),
    "Target audience": (
        "State the primary target audience in under 10 words. "
        "e.g. 'Design teams at mid-to-large companies'. No full sentences."
    ),
    "Strengths": (
        "List 2-3 core strengths as a short comma-separated list. "
        "e.g. 'Strong brand, deep integrations, generous free tier'. "
        "No full sentences."
    ),
    "Weaknesses": (
        "List 2-3 notable weaknesses as a short comma-separated list. "
        "e.g. 'Steep learning curve, expensive at scale, limited offline support'. "
        "No full sentences."
    ),
    "Recent news / funding": (
        "State the most recent notable news in one short sentence. "
        "e.g. 'Raised $100M Series C in Jan 2025' or 'Acquired by Adobe in 2024'. "
        "If nothing recent, return 'No major news found'."
    ),
}

DEFAULT_DIMENSION_PROMPT = (
    "Summarise in one concise phrase or short sentence. No lengthy explanations."
)


def research_competitor(
    competitor: str,
    company: str,
    classification: dict,
    dimensions: list[str],
    llm,
    search,
) -> dict:
    """
    Research a competitor across all dimensions in a single LLM call.

    Strategy:
        - Run one broad Tavily search covering the competitor generally
        - Build a single prompt that includes all dimension-specific instructions
        - Ask the LLM to return a JSON object with all dimensions at once
        - Reduces LLM calls from N (one per dimension) to 1 per competitor

    Returns: { dimension: "concise value" }
    """
    input_type = classification["type"]

    # One broad search query covering the competitor holistically
    if input_type == "standalone_product":
        query = f"{competitor} pricing features reviews vs {company} 2024 2025"
    else:
        query = f"{competitor} suite pricing features strengths weaknesses 2024 2025"

    search_results = search.invoke(query)
    snippets = "\n".join([r["content"] for r in search_results])

    # Build a combined instruction block for all dimensions
    dims_instruction = "\n".join([
        f'- "{dim}": {DIMENSION_PROMPTS.get(dim, DEFAULT_DIMENSION_PROMPT)}'
        for dim in dimensions
    ])

    dims_json_keys = ", ".join([f'"{dim}"' for dim in dimensions])

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a competitive intelligence analyst extracting structured data. "
            "Using ONLY the search results provided, fill in each dimension below "
            "following its specific instruction:\n\n"
            "{dims_instruction}\n\n"
            "Return ONLY a valid JSON object whose keys are exactly: {dims_json_keys}. "
            "No markdown, no explanation, no extra keys."
        )),
        ("human", (
            "Competitor: {competitor}\n"
            "Being compared to: {company}\n\n"
            "Search results:\n{snippets}"
        )),
    ])

    chain = prompt | llm | StrOutputParser()
    raw = chain.invoke({
        "dims_instruction": dims_instruction,
        "dims_json_keys": dims_json_keys,
        "competitor": competitor,
        "company": company,
        "snippets": snippets,
    })

    try:
        raw = raw.strip().lstrip("```json").rstrip("```").strip()
        parsed = json.loads(raw)
        # Ensure all requested dimensions are present
        return {dim: parsed.get(dim, "Not found").strip() for dim in dimensions}
    except Exception:
        return {dim: "Data unavailable." for dim in dimensions}