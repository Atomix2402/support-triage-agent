# src/eval.py
import pandas as pd
from pathlib import Path
from rich.console import Console
from rich.table import Table
from src.retriever import Retriever
from src.agent import run_ticket

console = Console()

SAMPLE_PATH = Path("data/raw/sample_support_tickets.csv")


def score(predicted: str, expected: str) -> bool:
    return str(predicted).strip().lower() == str(expected).strip().lower()


def run():
    df = pd.read_csv(SAMPLE_PATH)
    df.fillna("", inplace=True)

    console.print("\n[bold cyan]Loading retriever...[/bold cyan]")
    retriever = Retriever()
    retriever.load_index()

    results = []
    console.print(f"\n[bold]Running eval on {len(df)} sample tickets...[/bold]\n")

    for i, row in df.iterrows():
        issue = str(row["Issue"])
        subject = str(row["Subject"])
        company = str(row["Company"])
        expected_status = str(row["Status"]).strip().lower()
        expected_request_type = str(row["Request Type"]).strip().lower()

        pred = run_ticket(issue, subject, company, retriever)

        status_match = score(pred["status"], expected_status)
        type_match = score(pred["request_type"], expected_request_type)

        results.append({
            "ticket": issue[:60],
            "expected_status": expected_status,
            "predicted_status": pred["status"],
            "status_match": "✅" if status_match else "❌",
            "expected_type": expected_request_type,
            "predicted_type": pred["request_type"],
            "type_match": "✅" if type_match else "❌",
        })

        console.print(
            f"[{i+1}] status={status_match and '✅' or '❌'} type={type_match and '✅' or '❌'} | "
            f"{pred['status']} vs {expected_status} | {pred['request_type']} vs {expected_request_type}"
        )

    # Summary
    status_acc = sum(1 for r in results if r["status_match"] == "✅") / len(results) * 100
    type_acc = sum(1 for r in results if r["type_match"] == "✅") / len(results) * 100

    table = Table(title="Eval Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Score", style="green")
    table.add_row("Status Accuracy", f"{status_acc:.1f}%")
    table.add_row("Request Type Accuracy", f"{type_acc:.1f}%")
    table.add_row("Overall", f"{(status_acc + type_acc) / 2:.1f}%")
    console.print(f"\n")
    console.print(table)


if __name__ == "__main__":
    run()