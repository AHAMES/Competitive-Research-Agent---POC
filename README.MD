# Competitive Research Agent

An AI-powered competitive intelligence tool that researches and compares competitors for any company or product — and delivers a structured comparison table alongside a narrative analyst report.

Built as part of a transition from data science to AI engineering, using LangChain, Groq, and Tavily.

---

## What it does

1. **Classifies your input** — detects whether you entered a standalone product (e.g. Figma) or a company suite (e.g. Adobe), and adjusts its search strategy accordingly
2. **Identifies competitors** — autonomously finds the most relevant competitors using live web search
3. **Researches each competitor** — extracts structured data across your chosen dimensions
4. **Delivers a report** — a clean comparison table + a narrative analyst summary with strategic recommendations

---

## Tech stack

| Layer | Tool |
|---|---|
| Agent framework | LangChain |
| LLM | Groq (Llama 3 70B) |
| Web search | Tavily |
| UI | Streamlit |
| Deployment | Streamlit Cloud |

---

## Project structure

```
├── app.py                  # Streamlit UI
├── agent.py                # Orchestration — calls all components in order
├── researcher.py           # Input classification + competitor research
├── report_synthesizer.py   # Narrative report generation
├── utils.py                # LLM and search tool initialisation
├── requirements.txt
└── README.md
```

---

## Design decisions & known limitations

### Rate limit — intentional batching
Each competitor is researched in a **single LLM call** covering all dimensions at once, rather than one call per dimension. This was an intentional design decision to stay within Groq's free tier rate limits.

The tradeoff: individual dimension searches are broader and occasionally less precise than dedicated per-dimension queries would be. For a production deployment with a paid LLM provider, the `research_competitor()` function in `researcher.py` can be reverted to per-dimension calls for higher accuracy.

### Dimension count
Keeping the number of active research dimensions low (3–4) is recommended when using the free tier. The UI enforces smart defaults but allows customisation.

### Search freshness
Tavily's free tier returns up to 4 results per query. Results reflect publicly available web content and may not capture paywalled pricing pages or very recent news.

---

## Running locally

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API keys
```bash
export GROQ_API_KEY=your_groq_key
export TAVILY_API_KEY=your_tavily_key
```

On Windows:
```bash
set GROQ_API_KEY=your_groq_key
set TAVILY_API_KEY=your_tavily_key
```

### 3. Run
```bash
streamlit run app.py
```

---

## Deploying to Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo
3. Set `GROQ_API_KEY` and `TAVILY_API_KEY` under **Settings → Secrets**:
```toml
GROQ_API_KEY = "your_key_here"
TAVILY_API_KEY = "your_key_here"
```
4. Deploy — Streamlit Cloud will install `requirements.txt` automatically


---

## Future improvements

- [ ] Per-dimension search queries for higher accuracy (requires paid LLM tier)
- [ ] Step-by-step progress feedback in the UI during research
- [ ] Export report as PDF
- [ ] Result caching to avoid re-running the same company twice
- [ ] Support for custom LLM provider selection
