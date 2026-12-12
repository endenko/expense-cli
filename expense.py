#!/usr/bin/env python3
"""ExpenseCLI entry point — wrapper for `python expense.py`.

Usage:
    python3 expense.py <command> [options]
    python3 expense.py add 85000 "Ăn uống" "Cơm trưa" --date 2026-12-12
    python3 expense.py list --limit 10 --month 2026-12
    python3 expense.py report --month 2026-12
    python3 expense.py budget --month 2026-12 1500000
    python3 expense.py export csv
    python3 expense.py seed
"""
from expense_cli.cli import main

if __name__ == "__main__":
    main()
