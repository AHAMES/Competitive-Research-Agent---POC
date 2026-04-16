import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Competitive Research Agent",
    page_icon="🔍",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Typography & base */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=DM+Mono&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Hide default Streamlit header/footer */
    #MainMenu, footer, header { visibility: hidden; }

    /* Page background */
    .stApp { background-color: #0f1117; }

    /* Main container max-width */
    .block-container { max-width: 860px; padding-top: 2.5rem; }

    /* Section headers */
    .section-label {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #c4c9d4;
        margin-bottom: 0.4rem;
    }

    /* Dimension tags */
    .dim-tag {
        display: inline-block;
        background: #1e2130;
        border: 1px solid #2d3148;
        border-radius: 6px;
        padding: 4px 10px;
        font-size: 0.8rem;
        color: #a5b4fc;
        margin: 3px;
        font-family: 'DM Mono', monospace;
    }

    /* Result card */
    .result-card {
        background: #161926;
        border: 1px solid #2d3148;
        border-radius: 12px;
        padding: 1.5rem;
        margin-top: 1rem;
    }

    /* Divider */
    hr { border-color: #1e2130; }

    /* Streamlit button override */
    .stButton > button {
        background: #4f46e5;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.55rem 1.8rem;
        font-weight: 600;
        font-size: 0.95rem;
        width: 100%;
        transition: background 0.2s;
    }
    .stButton > button:hover { background: #4338ca; }

    /* Text input */
    .stTextInput > div > div > input {
        background: #161926;
        border: 1px solid #2d3148;
        border-radius: 8px;
        color: #e5e7eb;
        font-size: 1rem;
        padding: 0.6rem 0.9rem;
    }
    .stTextInput > div > div > input::placeholder {
        color: #9ca3af;
        opacity: 1;
    }

    /* Caption text */
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: #9ca3af !important;
        font-size: 0.85rem !important;
    }

    /* Multiselect */
    .stMultiSelect > div {
        background: #161926;
        border: 1px solid #2d3148;
        border-radius: 8px;
    }

    /* Spinner text */
    .stSpinner > div { color: #a5b4fc !important; }
</style>
""", unsafe_allow_html=True)


# ── Default research dimensions ───────────────────────────────────────────────
DEFAULT_DIMENSIONS = [
    "Pricing & plans",
    "Key features",
    "Target audience",
    "Strengths",
    "Weaknesses",
    "Recent news / funding",
]

# ── Session state init ────────────────────────────────────────────────────────
if "report" not in st.session_state:
    st.session_state.report = None
if "table" not in st.session_state:
    st.session_state.table = None
if "running" not in st.session_state:
    st.session_state.running = False


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h2 style='color:#e6eaf7';> Competitive Research Agent </h2>", unsafe_allow_html=True)
st.markdown(
    "<p style='color:#9ca3af;font-size:0.95rem;margin-top:-0.5rem;'>"
    "Enter a company or product. The agent will identify competitors and "
    "produce a structured comparison report.</p>",
    unsafe_allow_html=True,
)
st.divider()


# ── Input section ─────────────────────────────────────────────────────────────
col1, col2 = st.columns([2, 1], gap="large")

with col1:
    st.markdown("<div class='section-label'>Company or product name</div>", unsafe_allow_html=True)
    company = st.text_input(
        label="company",
        placeholder="e.g. Notion, Figma, Linear...",
        label_visibility="collapsed",
    )

with col2:
    st.markdown("<div class='section-label'>Number of competitors</div>", unsafe_allow_html=True)
    num_competitors = st.selectbox(
        label="num",
        options=[3, 4, 5],
        index=0,
        label_visibility="collapsed",
    )

st.markdown("<div class='section-label' style='margin-top:1rem;'>Research dimensions</div>", unsafe_allow_html=True)
st.caption("These are the default dimensions. Add, remove, or reorder to suit your needs.")

dimensions = st.multiselect(
    label="dimensions",
    options=DEFAULT_DIMENSIONS + ["Market share", "Integrations", "Customer reviews", "Geographic focus"],
    default=DEFAULT_DIMENSIONS,
    label_visibility="collapsed",
)

# Custom dimension input
st.markdown("<div class='section-label' style='margin-top:0.8rem;'>Add a custom dimension</div>", unsafe_allow_html=True)
custom_col1, custom_col2 = st.columns([3, 1])
with custom_col1:
    custom_dim = st.text_input(
        label="custom",
        placeholder="e.g. API quality, Mobile app experience...",
        label_visibility="collapsed",
    )
with custom_col2:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Add", use_container_width=True):
        if custom_dim and custom_dim not in dimensions:
            dimensions.append(custom_dim)
            st.rerun()

# Show active dimensions as tags
if dimensions:
    tags_html = "".join(f"<span class='dim-tag'>{d}</span>" for d in dimensions)
    st.markdown(f"<div style='margin-top:0.5rem;'>{tags_html}</div>", unsafe_allow_html=True)

st.divider()


# ── Run button ────────────────────────────────────────────────────────────────
run_disabled = not company.strip() or not dimensions
if st.button("🚀 Run Research", disabled=run_disabled, use_container_width=False):
    st.session_state.running = True
    st.session_state.report = None
    st.session_state.table = None


# ── Agent execution (placeholder — will be replaced with real agent) ──────────
if st.session_state.running:
    with st.spinner("Agent is researching... this may take 30–60 seconds."):

        # ── TODO: Replace this block with real LangChain agent call ──────────
        # from agent import run_research_agent
        # result = run_research_agent(company, dimensions, num_competitors)
        # st.session_state.table = result["table"]
        # st.session_state.report = result["narrative"]
        # ─────────────────────────────────────────────────────────────────────

        # Placeholder output for UI testing
        import time
        time.sleep(2)

        st.session_state.table = {
            "competitors": ["Competitor A", "Competitor B", "Competitor C"],
            "dimensions": dimensions,
            "data": {
                "Competitor A": {d: "Lorem ipsum finding..." for d in dimensions},
                "Competitor B": {d: "Lorem ipsum finding..." for d in dimensions},
                "Competitor C": {d: "Lorem ipsum finding..." for d in dimensions},
            }
        }

        st.session_state.report = (
            f"**Summary for {company}**\n\n"
            "This is a placeholder narrative summary. Once the LangChain agent is wired up, "
            "this section will contain a synthesized analysis comparing all competitors across "
            "the selected dimensions, highlighting key differentiators and strategic insights."
        )

        st.session_state.running = False
        st.rerun()


# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.table and st.session_state.report:
    st.markdown("<h3 style='color:#e6eaf7';> Comparison Table </h3>", unsafe_allow_html=True)

    table_data = st.session_state.table
    competitors = table_data["competitors"]
    dims = table_data["dimensions"]

    # Build a simple dict for st.dataframe
    import pandas as pd
    rows = {dim: [table_data["data"][c][dim] for c in competitors] for dim in dims}
    df = pd.DataFrame(rows, index=competitors).T
    st.dataframe(df, use_container_width=True)

    st.markdown("<h3 style='color:#e6eaf7';> Narrative Summary </h3>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='result-card' style='color:#cfd1d6';>{st.session_state.report}</div>",
        unsafe_allow_html=True,
    )

    st.divider()
    st.caption("Powered by LangChain · Groq · Tavily")