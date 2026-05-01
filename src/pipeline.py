# pipeline.py — main entrypoint: reads support_tickets.csv → runs agent → writes output.csv
# src/pipeline.py
import pandas as pd
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table
from src.retriever import Retriever
from src.agent import run_ticket

console = Console()

INPUT_PATH = Path("data/raw/support_tickets.csv")
OUTPUT_PATH = Path("outputs/output.csv")


def run():
    OUTPUT_PATH.parent.mkdir(exist_ok=True)

    # Load retriever
    console.print("\n[bold cyan]Loading retriever...[/bold cyan]")
    retriever = Retriever()
    retriever.load_index()

    # Load tickets
    df = pd.read_csv(INPUT_PATH)
    df.fillna("", inplace=True)
    total = len(df)
    console.print(f"[green]Loaded {total} tickets from {INPUT_PATH}[/green]\n")

    results = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Processing tickets...", total=total)

        for i, row in df.iterrows():
            issue = str(row["Issue"])
            subject = str(row["Subject"])
            company = str(row["Company"])

            progress.update(task, description=f"[{i+1}/{total}] {company} — {subject[:40]}")

            try:
                result = run_ticket(issue, subject, company, retriever)
            except Exception as e:
                console.print(f"[red]Error on row {i+1}: {e}[/red]")
                result = {
                    "status": "escalated",
                    "product_area": "unknown",
                    "response": "An error occurred. Please contact support directly.",
                    "justification": f"Pipeline error: {str(e)}",
                    "request_type": "invalid",
                }

            results.append(result)
            progress.advance(task)

    # Build output dataframe
    out_df = pd.DataFrame(results)
    out_df.insert(0, "Issue", df["Issue"].values)
    out_df.insert(1, "Company", df["Company"].values)
    out_df.to_csv(OUTPUT_PATH, index=False)

    # Summary table
    console.print(f"\n[bold green]✓ Done! Output saved to {OUTPUT_PATH}[/bold green]\n")
    table = Table(title="Triage Summary")
    table.add_column("Status", style="cyan")
    table.add_column("Count", style="green")

    for status, count in out_df["status"].value_counts().items():
        table.add_row(status, str(count))
    console.print(table)

    table2 = Table(title="Request Types")
    table2.add_column("Type", style="cyan")
    table2.add_column("Count", style="green")
    for rt, count in out_df["request_type"].value_counts().items():
        table2.add_row(rt, str(count))
    console.print(table2)


if __name__ == "__main__":
    run()