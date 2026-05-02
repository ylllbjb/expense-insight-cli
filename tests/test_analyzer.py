from __future__ import annotations

import unittest
from datetime import date

from expense_insight_cli.analyzer import Expense, build_report, parse_budget, summarize_by_category


class AnalyzerTests(unittest.TestCase):
    def test_summarize_by_category(self) -> None:
        expenses = [
            Expense(date(2026, 5, 1), "Food", 10.0),
            Expense(date(2026, 5, 2), "Food", 5.0),
            Expense(date(2026, 5, 3), "Books", 20.0),
        ]

        self.assertEqual(summarize_by_category(expenses), {"Books": 20.0, "Food": 15.0})

    def test_build_report_with_budget_alert(self) -> None:
        expenses = [Expense(date(2026, 5, 1), "Food", 30.0)]
        report = build_report(expenses, budgets={"Food": 20.0})

        self.assertEqual(report["total"], 30.0)
        self.assertEqual(report["budget_alerts"][0]["over_by"], 10.0)

    def test_parse_budget(self) -> None:
        self.assertEqual(parse_budget(["Food=100", "Transport=50"]), {"Food": 100.0, "Transport": 50.0})


if __name__ == "__main__":
    unittest.main()
