# Support Triage Agent

Multi-domain support triage agent for HackerRank, Claude, and Visa support tickets.

## Stack
- **Classify/triage**: Groq (llama-3.3-70b) — fast, low-latency
- **Response generation**: OpenRouter (mistral-7b) — longer context
- **Vector search**: ChromaDB (local) + sentence-transformers
- **Scraping**: BeautifulSoup4

## Setup

```bash
# 1. Clone and enter
git clone https://github.com/Atomix2402/support-triage-agent
cd support-triage-agent

# 2. Create env and install
uv venv
uv pip install -e .

# 3. Add API keys
cp .env.example .env
# Edit .env with your keys

# 4. Scrape support corpus
uv run python -m src.scraper

# 5. Run triage pipeline
uv run python -m src.pipeline
```

## Output
Results saved to `outputs/output.csv` with columns:
`status`, `product_area`, `response`, `justification`, `request_type`
