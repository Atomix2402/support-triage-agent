# scraper.py — fetches support docs from 3 domains into data/corpus/
import json
import time
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from rich.console import Console

console = Console()

CORPUS_DIR = Path("data/corpus")
DOMAINS = {
    "hackerrank": {
        "sitemap": "https://support.hackerrank.com/sitemap.xml",
        "base": "https://support.hackerrank.com",
    },
    "claude": {
        "sitemap": "https://support.claude.com/sitemap.xml",
        "base": "https://support.claude.com",
    },
    "visa": {
        "start": "https://www.visa.co.in/support.html",
        "base": "https://www.visa.co.in",
    },
}

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; support-triage-bot/1.0)"}

def get_urls_from_sitemap(sitemap_url:str) -> list[str]:
    """Extract all article URLs from a sitemap.xml"""
    try:
        resp = requests.get(sitemap_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "lxml-xml")
        urls = [loc.text.strip() for loc in soup.find_all("loc")]
        return urls
    except Exception as e:
        console.print(f"[red]Sitemap fetch failed: {e}[/red]")
        return []

def scrape_page(url: str) -> dict | None:
    """Scrape a single support article page"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "html.parser")

        # Try common article content selectors
        title = ""
        for sel in ["h1", "title"]:
            tag = soup.find(sel)
            if tag:
                title = tag.get_text(strip=True)
                break

        # Try common content containers
        body = ""
        for sel in ["article", "main", ".article-body", ".content", "#main-content"]:
            tag = soup.select_one(sel)
            if tag:
                body = tag.get_text(separator=" ", strip=True)
                break

        if not body:
            body = soup.get_text(separator=" ", strip=True)[:3000]

        if len(body) < 100:  # skip near-empty pages
            return None

        return {"url": url, "title": title, "body": body[:4000]}
    except Exception as e:
        console.print(f"[yellow]Skip {url}: {e}[/yellow]")
        return None
    

def scrape_visa(start_url: str, base: str) -> list[dict]:
    """Visa has no sitemap — crawl links from support page"""
    articles = []
    try:
        resp = requests.get(start_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        links = set()
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("/support") or "visa.co.in/support" in href:
                full = href if href.startswith("http") else base + href
                links.add(full)
        links.add(start_url)

        for url in list(links)[:40]:  # cap at 40 pages
            doc = scrape_page(url)
            if doc:
                articles.append(doc)
            time.sleep(0.3)
    except Exception as e:
        console.print(f"[red]Visa crawl failed: {e}[/red]")
    return articles

def scrape_domain(name: str, config: dict) -> list[dict]:
    articles = []

    if name == "visa":
        articles = scrape_visa(config["start"], config["base"])
    else:
        urls = get_urls_from_sitemap(config["sitemap"])
        console.print(f"[cyan]{name}[/cyan]: found {len(urls)} URLs in sitemap")
        for url in urls[:80]:  # cap at 80 articles per domain
            doc = scrape_page(url)
            if doc:
                articles.append(doc)
            time.sleep(0.2)

    return articles

def run():
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)

    for name, config in DOMAINS.items():
        console.print(f"\n[bold green]Scraping {name}...[/bold green]")
        articles = scrape_domain(name, config)
        out_path = CORPUS_DIR / f"{name}.json"
        with open(out_path, "w") as f:
            json.dump(articles, f, indent=2)
        console.print(f"[green]✓ {name}: {len(articles)} articles → {out_path}[/green]")

if __name__ == "__main__":
    run()