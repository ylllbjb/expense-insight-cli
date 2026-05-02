from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass(frozen=True)
class Expense:
    date: date
    category: str
    amount: float
    note: str = ""


def parse_expense(row: dict[str, str]) -> Expense:
    try:
        spent_on = datetime.strptime(row["date"], "%Y-%m-%d").date()
        category = row["category"].strip() or "Uncategorized"
        amount = float(row["amount"])
    except KeyError as exc:
        raise ValueError(f"Missing required column: {exc.args[0]}") from exc
    except ValueError as exc:
        raise ValueError(f"Invalid expense row: {row}") from exc

    return Expense(
        date=spent_on,
        category=category,
        amount=amount,
        note=row.get("note", "").strip(),
    )


def load_expenses(path: Path) -> list[Expense]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [parse_expense(row) for row in reader]


def summarize_by_category(expenses: list[Expense]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.category] += expense.amount
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def summarize_by_month(expenses: list[Expense]) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for expense in expenses:
        totals[expense.date.strftime("%Y-%m")] += expense.amount
    return dict(sorted(totals.items()))


def budget_alerts(category_totals: dict[str, float], budgets: dict[str, float]) -> list[dict[str, float | str]]:
    alerts: list[dict[str, float | str]] = []
    for category, budget in budgets.items():
        actual = category_totals.get(category, 0.0)
        if actual > budget:
            alerts.append(
                {
                    "category": category,
                    "budget": round(budget, 2),
                    "actual": round(actual, 2),
                    "over_by": round(actual - budget, 2),
                }
            )
    return alerts


def build_report(expenses: list[Expense], budgets: dict[str, float] | None = None) -> dict[str, object]:
    budgets = budgets or {}
    category_totals = summarize_by_category(expenses)
    month_totals = summarize_by_month(expenses)
    total = round(sum(expense.amount for expense in expenses), 2)
    return {
        "total": total,
        "transaction_count": len(expenses),
        "category_totals": {key: round(value, 2) for key, value in category_totals.items()},
        "month_totals": {key: round(value, 2) for key, value in month_totals.items()},
        "budget_alerts": budget_alerts(category_totals, budgets),
    }


def render_markdown(report: dict[str, object]) -> str:
    lines = [
        "# Expense Report",
        "",
        f"- Total spending: {report['total']}",
        f"- Transactions: {report['transaction_count']}",
        "",
        "## By Category",
        "",
    ]
    for category, amount in dict(report["category_totals"]).items():
        lines.append(f"- {category}: {amount}")

    lines.extend(["", "## By Month", ""])
    for month, amount in dict(report["month_totals"]).items():
        lines.append(f"- {month}: {amount}")

    alerts = list(report["budget_alerts"])
    if alerts:
        lines.extend(["", "## Budget Alerts", ""])
        for alert in alerts:
            lines.append(
                f"- {alert['category']}: spent {alert['actual']} "
                f"against budget {alert['budget']} "
                f"(over by {alert['over_by']})"
            )

    return "\n".join(lines) + "\n"


def parse_budget(values: list[str]) -> dict[str, float]:
    budgets: dict[str, float] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"Budget must look like Category=100, got: {value}")
        category, amount = value.split("=", 1)
        budgets[category.strip()] = float(amount)
    return budgets


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze personal expenses from CSV.")
    parser.add_argument("--csv", required=True, help="Expense CSV path.")
    parser.add_argument("--budget", action="append", default=[], help="Category budget, e.g. Food=250.")
    parser.add_argument("--json", action="store_true", help="Write JSON instead of Markdown.")
    parser.add_argument("--output", help="Output file. Defaults to stdout.")
    args = parser.parse_args()

    expenses = load_expenses(Path(args.csv))
    report = build_report(expenses, budgets=parse_budget(args.budget))
    content = json.dumps(report, indent=2, default=str) if args.json else render_markdown(report)

    if args.output:
        Path(args.output).write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
