# Progress Tracker — Support Triage Agent

## Project Info
- Repo: https://github.com/Atomix2402/support-triage-agent
- Stack: Groq (classify) + OpenRouter (respond) + ChromaDB (retrieval) + BeautifulSoup (scrape)
- Input: data/raw/support_tickets.csv (29 rows, 3 cols)
- Output: outputs/output.csv (5 cols: status, product_area, response, justification, request_type)

## Domains
- HackerRank: https://support.hackerrank.com/
- Claude: https://support.claude.com/en/
- Visa: https://www.visa.co.in/support.html

## Milestones

### ✅ M1 — Project Scaffold
- Directory structure created
- pyproject.toml with all deps
- .env.example, .gitignore
- Stub files: scraper.py, retriever.py, agent.py, pipeline.py
- CSVs copied to data/raw/

### ⬜ M2 — Scraper (src/scraper.py)
Fetch support articles from 3 domains → data/corpus/{hackerrank,claude,visa}.json

### ⬜ M3 — Retriever (src/retriever.py)
Load corpus into ChromaDB, expose search(query, company, k) 

### ⬜ M4 — Agent (src/agent.py)
- Groq: classify ticket (request_type, urgency, escalate flag, product_area)
- OpenRouter: generate grounded response using retrieved docs

### ⬜ M5 — Pipeline (src/pipeline.py)
End-to-end: CSV → agent → output.csv with rich terminal progress

### ⬜ M6 — GitHub Push
Init git, push to Atomix2402/support-triage-agent
