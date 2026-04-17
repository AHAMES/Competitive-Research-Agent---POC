from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def synthesise_report(
    company: str,
    classification: dict,
    competitors: list[str],
    dimensions: list[str],
    data: dict,
    llm,
) -> str:
    """
    Synthesise all structured research into a narrative report.
    The prompt is shaped by whether the input is a product or a suite.
    """
    input_type = classification["type"]
    rationale = classification["rationale"]

    # Flatten structured data into readable block
    data_str = ""
    for comp in competitors:
        data_str += f"\n### {comp}\n"
        for dim in dimensions:
            val = data.get(comp, {}).get(dim, "N/A")
            data_str += f"- {dim}: {val}\n"

    # Tailor the analyst framing based on classification
    if input_type == "standalone_product":
        framing = (
            f"{company} is a standalone product. "
            "Focus the analysis on feature differentiation, pricing competitiveness, "
            "and which tool is best suited for which use case."
        )
    else:
        framing = (
            f"{company} is a company offering a broad suite of products. "
            "Focus the analysis on ecosystem breadth, enterprise positioning, "
            "and which suite offers the most complete solution for different buyer profiles."
        )

    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a strategic business analyst writing a competitive intelligence report.\n\n"
            "Context: {framing}\n\n"
            "Write a clear, insightful narrative (3-5 paragraphs) that:\n"
            "1) Identifies the strongest competitor and explains why\n"
            "2) Highlights the most important differentiators across the field\n"
            "3) Points out key opportunities or threats for {company}\n"
            "4) Closes with one sharp strategic recommendation\n\n"
            "Use plain English. No bullet points. No markdown headers. "
            "Write as if presenting to a senior business audience."
        )),
        ("human", (
            "Company/product being researched: {company}\n"
            "Classification note: {rationale}\n"
            "Competitors analysed: {competitors}\n\n"
            "Structured comparison data:\n{data}"
        )),
    ])

    chain = prompt | llm | StrOutputParser()
    return chain.invoke({
        "company": company,
        "framing": framing,
        "rationale": rationale,
        "competitors": ", ".join(competitors),
        "data": data_str,
    })