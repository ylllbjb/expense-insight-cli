# Expense Insight CLI

A lightweight personal finance helper that reads a CSV file and generates category totals, monthly totals, top spending categories, and budget alerts.

## CSV Format

```csv
date,category,amount,note
2026-04-01,Food,18.50,Lunch
2026-04-03,Transport,3.00,Metro
```

## Quick Start

```powershell
python -m expense_insight_cli.analyzer --csv sample_expenses.csv
python -m expense_insight_cli.analyzer --csv sample_expenses.csv --budget Food=250 --budget Transport=80 --output expense_report.md
```

## Install For Development

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e .
python -m unittest discover -s tests -p "test_*.py"
```

## Features

- Category-level spending summaries.
- Month-level spending summaries.
- Budget alerts by category.
- Markdown or JSON output.
- Uses only the Python standard library.
