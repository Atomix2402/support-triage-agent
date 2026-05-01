# retriever.py — loads corpus into ChromaDB, exposes search()
import json
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer
from rich.console import Console

console = Console()
CORPUS_DIR = Path("data/corpus")
CHROMA_DIR = Path("chroma_db")
COMPANY_TO_FILE = {
    "hackerrank": "hackerrank.json",
    "claude": "claude.json",
    "visa": "visa.json",
}
EMBED_MODEL = "all-MiniLM-L6-v2"

class Retriever:
    def __init__(self):
        self.model = SentenceTransformer(EMBED_MODEL)
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collections: dict = {}
    
    def build_index(self):
        """Load corpus JSONs and index into ChromaDB. Run once."""
        for company, filename in COMPANY_TO_FILE.items():
            path = CORPUS_DIR / filename
            if not path.exists():
                console.print(f"[red]Missing corpus: {path}[/red]")
                continue
            with open(path, "r") as f:
                articles = json.load(f)

            try:
                self.client.delete_collection(company)
            except Exception:
                pass

            collection = self.client.create_collection(company)
            docs, ids, embeddings = [], [], []
            for i, article in enumerate(articles):
                text = f"{article['title']} {article['body']}"
                embedding = self.model.encode(text).tolist()
                docs.append(text[:2000])
                ids.append(f"{company}_{i}")
                embeddings.append(embedding)

            collection.add(documents=docs, ids=ids, embeddings=embeddings)
            self.collections[company] = collection
            console.print(f"[green]✓ Indexed {len(docs)} docs for {company}[/green]")
     
    def load_index(self):
        """Load existing ChromaDB collections (after build_index was run)."""
        for company in COMPANY_TO_FILE:
            try:
                self.collections[company] = self.client.get_collection(company)
            except Exception:
                console.print(f"[yellow]No index found for {company}, run build_index first[/yellow]")

    def search(self, query: str, company: str, k: int = 3) -> list[str]:
        """Return top-k relevant doc snippets for a query."""
        company = company.lower()
        if company not in self.collections:
            # fallback: search all
            results = []
            for col in self.collections.values():
                embedding = self.model.encode(query).tolist()
                res = col.query(query_embeddings=[embedding], n_results=min(k, col.count()))
                results.extend(res["documents"][0])
            return results[:k]

        col = self.collections[company]
        embedding = self.model.encode(query).tolist()
        res = col.query(query_embeddings=[embedding], n_results=min(k, col.count()))
        return res["documents"][0]

if __name__ == "__main__":
    r = Retriever()
    r.build_index()
    console.print("\n[bold]Test search:[/bold]")
    results = r.search("how to delete my account", "hackerrank", k=2)
    for i, doc in enumerate(results):
        console.print(f"\n[cyan]Result {i+1}:[/cyan] {doc[:300]}")
    
    
                