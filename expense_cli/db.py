"""Storage layer: SQLite. Pure functions, no I/O except file access."""
import csv
import json
import sqlite3
from datetime import date
from pathlib import Path

CATEGORIES = ["Ăn uống", "Đi lại", "Mua sắm", "Giải trí", "Hóa đơn", "Sức khỏe", "Khác"]
DB_DEFAULT = Path.home() / ".expense_cli" / "expenses.db"
BUDGETS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS budgets (
    month TEXT PRIMARY KEY,
    amount REAL NOT NULL
)
"""
EXPENSES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK(amount > 0),
    category TEXT NOT NULL,
    note TEXT DEFAULT '',
    date TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
"""

def get_connection(db_path=None):
    path = Path(db_path) if db_path else DB_DEFAULT
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(EXPENSES_TABLE_SQL)
    conn.execute(BUDGETS_TABLE_SQL)
    conn.commit()
    return conn

def fmt_money(n):
    return f"{n:,.0f} ₫"

def validate_amount(amount):
    return isinstance(amount, (int, float)) and amount > 0

def validate_category(category):
    return category in CATEGORIES

def add_expense(amount, category, note="", exp_date=None, db_path=None):
    if not validate_amount(amount):
        raise ValueError("Số tiền phải > 0")
    if not validate_category(category):
        raise ValueError(f"Danh mục không hợp lệ. Chọn: {', '.join(CATEGORIES)}")
    exp_date = exp_date or date.today().isoformat()
    try:
        date.fromisoformat(exp_date)
    except ValueError:
        raise ValueError(f"Ngày không hợp lệ: {exp_date} (dùng YYYY-MM-DD)")
    conn = get_connection(db_path)
    cur = conn.execute(
        "INSERT INTO expenses (amount, category, note, date) VALUES (?, ?, ?, ?)",
        (float(amount), category, note or "", exp_date),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

def list_expenses(limit=20, month=None, db_path=None):
    conn = get_connection(db_path)
    if month:
        rows = conn.execute(
            "SELECT id, amount, category, note, date FROM expenses WHERE date LIKE ? ORDER BY date DESC, id DESC LIMIT ?",
            (month + "%", limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, amount, category, note, date FROM expenses ORDER BY date DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    return rows

def delete_expense(exp_id, db_path=None):
    conn = get_connection(db_path)
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (exp_id,))
    conn.commit()
    affected = cur.rowcount
    conn.close()
    return affected > 0

def month_report(month=None, db_path=None):
    month = month or date.today().strftime("%Y-%m")
    conn = get_connection(db_path)
    cat_rows = conn.execute(
        "SELECT category, SUM(amount), COUNT(*) FROM expenses WHERE date LIKE ? GROUP BY category ORDER BY SUM(amount) DESC",
        (month + "%",),
    ).fetchall()
    total_row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0), COUNT(*) FROM expenses WHERE date LIKE ?",
        (month + "%",),
    ).fetchone()
    budget_row = conn.execute("SELECT amount FROM budgets WHERE month = ?", (month,)).fetchone()
    conn.close()
    total = total_row[0] or 0
    budget = (budget_row[0] if budget_row else 0) or 0
    return {
        "month": month,
        "total": total,
        "count": total_row[1] or 0,
        "by_category": [{"category": r[0], "amount": r[1], "count": r[2], "pct": (r[1] / total * 100 if total else 0)} for r in cat_rows],
        "budget": budget,
        "remaining": budget - total if budget else None,
    }

def export_csv(filename="expenses.csv", db_path=None):
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT id, amount, category, note, date, created_at FROM expenses ORDER BY date"
    ).fetchall()
    conn.close()
    with Path(filename).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "amount", "category", "note", "date", "created_at"])
        w.writerows(rows)
    return len(rows)

def export_json(filename="expenses.json", db_path=None):
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT id, amount, category, note, date FROM expenses ORDER BY date"
    ).fetchall()
    conn.close()
    data = [{"id": r[0], "amount": r[1], "category": r[2], "note": r[3], "date": r[4]} for r in rows]
    Path(filename).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(data)

def get_budget(month=None, db_path=None):
    month = month or date.today().strftime("%Y-%m")
    conn = get_connection(db_path)
    row = conn.execute("SELECT amount FROM budgets WHERE month = ?", (month,)).fetchone()
    conn.close()
    return row[0] if row else None

def set_budget(month, amount, db_path=None):
    if not validate_amount(amount):
        raise ValueError("Ngân sách phải > 0")
    conn = get_connection(db_path)
    conn.execute(
        "INSERT INTO budgets (month, amount) VALUES (?, ?) ON CONFLICT(month) DO UPDATE SET amount = excluded.amount",
        (month, float(amount)),
    )
    conn.commit()
    conn.close()
    return float(amount)
