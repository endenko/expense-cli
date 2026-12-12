"""Unit tests for ExpenseCLI — SQLite backend."""
import json
import tempfile
import unittest
from pathlib import Path

from expense_cli.db import (
    CATEGORIES, add_expense, list_expenses, delete_expense, month_report,
    export_csv, export_json, get_budget, set_budget, fmt_money, validate_amount, validate_category,
)


class TempDBTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, amount, category="Ăn uống", note="", d=None):
        return add_expense(amount, category, note, d, db_path=self.db)

    def test_add_and_list(self):
        self.add(85000, "Ăn uống", "Cơm trưa", "2026-12-10")
        rows = list_expenses(10, db_path=self.db)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2], "Ăn uống")
        self.assertEqual(rows[0][1], 85000)

    def test_validate_amount(self):
        self.assertFalse(validate_amount(0))
        self.assertFalse(validate_amount(-5))
        self.assertFalse(validate_amount("abc"))
        self.assertTrue(validate_amount(1000))

    def test_validate_category(self):
        self.assertTrue(validate_category("Ăn uống"))
        self.assertFalse(validate_category("invalid-cat"))

    def test_add_invalid(self):
        with self.assertRaises(ValueError):
            self.add(-1)
        with self.assertRaises(ValueError):
            self.add(100, "invalid")
        with self.assertRaises(ValueError):
            self.add(100, "Ăn uống", d="not-a-date")

    def test_month_report_totals(self):
        self.add(85000, "Ăn uống", "", "2026-12-10")
        self.add(320000, "Mua sắm", "", "2026-12-11")
        self.add(150000, "Giải trí", "", "2026-11-11")  # different month
        rep = month_report("2026-12", db_path=self.db)
        self.assertEqual(rep["total"], 405000)
        self.assertEqual(rep["count"], 2)
        cats = {c["category"] for c in rep["by_category"]}
        self.assertEqual(cats, {"Ăn uống", "Mua sắm"})

    def test_budget_set_and_get(self):
        set_budget("2026-12", 1500000, db_path=self.db)
        self.assertEqual(get_budget("2026-12", db_path=self.db), 1500000)
        self.assertIsNone(get_budget("2026-11", db_path=self.db))

    def test_budget_invalid_raises(self):
        with self.assertRaises(ValueError):
            set_budget("2026-12", 0, db_path=self.db)

    def test_report_includes_budget_remaining(self):
        self.add(500000, "Ăn uống", "", "2026-12-05")
        set_budget("2026-12", 1500000, db_path=self.db)
        rep = month_report("2026-12", db_path=self.db)
        self.assertEqual(rep["remaining"], 1000000)

    def test_delete(self):
        new_id = self.add(10000)
        self.assertTrue(delete_expense(new_id, db_path=self.db))
        self.assertEqual(list_expenses(10, db_path=self.db), [])

    def test_export_csv(self):
        out = Path(self.tmp.name) / "out.csv"
        self.add(10000, "Ăn uống", "Test", "2026-12-10")
        n = export_csv(str(out), db_path=self.db)
        self.assertEqual(n, 1)
        content = out.read_text(encoding="utf-8")
        self.assertIn("id,amount,category,note,date", content)
        self.assertIn("Ăn uống", content)

    def test_export_json(self):
        out = Path(self.tmp.name) / "out.json"
        self.add(10000, "Đi lại", "Xe", "2026-12-10")
        n = export_json(str(out), db_path=self.db)
        data = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(n, 1)
        self.assertEqual(data[0]["category"], "Đi lại")

    def test_list_filter_by_month(self):
        self.add(10000, "Ăn uống", "", "2026-12-05")
        self.add(20000, "Ăn uống", "", "2026-11-05")
        rows = list_expenses(10, "2026-12", db_path=self.db)
        self.assertEqual(len(rows), 1)

    def test_fmt_money(self):
        self.assertEqual(fmt_money(1500000), "1,500,000 ₫")


if __name__ == "__main__":
    unittest.main()
