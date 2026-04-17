from utils import get_llm, get_search_tool
from researcher import classify_input, identify_competitors, research_competitor
from report_synthesizer import synthesise_report


def run_research_agent(
    company: str,
    dimensions: list[str],
    num_competitors: int = 3,
) -> dict:
    """
    Orchestrates the full competitive research pipeline.

    Steps:
        1. Classify input (standalone product vs company suite)
        2. Identify competitors using classification-aware search
        3. Research each competitor across all dimensions
        4. Synthesise findings into a narrative report

    Returns:
        {
            "competitors": [...],
            "dimensions": [...],
            "data": { "Competitor": { "Dimension": "value" } },
            "narrative": "Full narrative report",
            "classification": { "type": ..., "search_label": ..., "rationale": ... }
        }
    """
    llm = get_llm()
    search = get_search_tool()

    # Step 1 — classify input
    classification = classify_input(company, llm)

    # Step 2 — identify competitors
    competitors = identify_competitors(company, classification, num_competitors, llm, search)

    # Step 3 — research each competitor
    data = {}
    for competitor in competitors:
        data[competitor] = research_competitor(
            competitor, company, classification, dimensions, llm, search
        )

    # Step 4 — synthesise report
    narrative = synthesise_report(company, classification, competitors, dimensions, data, llm)

    return {
        "competitors": competitors,
        "dimensions": dimensions,
        "data": data,
        "narrative": narrative,
        "classification": classification,
    }