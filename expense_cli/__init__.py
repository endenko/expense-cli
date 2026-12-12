"""ExpenseCLI — quản lý chi tiêu cá nhân qua dòng lệnh.

Cấu trúc:
    expense_cli/
    ├── __init__.py    # version + public API
    ├── db.py          # SQLite + CRUD + báo cáo
    ├── cli.py         # argparse entry point
    └── __main__.py    # python -m expense_cli
"""
from .db import (
    CATEGORIES, get_connection, add_expense, list_expenses, delete_expense,
    month_report, export_csv, export_json, get_budget, set_budget,
)

__version__ = "1.1.0"
__all__ = [
    "CATEGORIES", "get_connection", "add_expense", "list_expenses",
    "delete_expense", "month_report", "export_csv", "export_json",
    "get_budget", "set_budget",
]
