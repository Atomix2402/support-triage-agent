import json
import pandas as pd

# Load sample tickets
df = pd.read_csv("data/raw/sample_support_tickets.csv")

# Load existing corpus files
for company_col, filename in [("HackerRank", "hackerrank.json"), ("Claude", "claude.json"), ("Visa", "visa.json")]:
    with open(f"data/corpus/{filename}") as f:
        articles = json.load(f)

    # Add sample Q&A pairs as extra docs
    company_rows = df[df["Company"].str.lower() == company_col.lower()]
    for _, row in company_rows.iterrows():
        articles.append({
            "url": "sample_corpus",
            "title": str(row.get("Subject", "")),
            "body": f"Question: {row['Issue']}\nAnswer: {row['Response']}"
        })

    with open(f"data/corpus/{filename}", "w") as f:
        json.dump(articles, f, indent=2)

    print(f"{filename}: now has {len(articles)} docs")