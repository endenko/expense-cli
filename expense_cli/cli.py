"""CLI entry point: python -m expense_cli (or python expense.py)"""
import argparse
import sys
from datetime import date

from . import __version__
from .db import (
    CATEGORIES, add_expense, list_expenses, delete_expense, month_report,
    export_csv, export_json, get_budget, set_budget, fmt_money,
)

def seed(db_path=None):
    demo = [
        (85000, "Ăn uống", "Cơm trưa văn phòng", "2026-12-10"),
        (50000, "Đi lại", "Xăng xe", "2026-12-10"),
        (320000, "Mua sắm", "Áo thun mới", "2026-12-11"),
        (120000, "Hóa đơn", "Điện nước tháng 11", "2026-12-11"),
        (150000, "Giải trí", "Xem phim + bắp", "2026-12-12"),
        (45000, "Ăn uống", "Cà phê sáng", "2026-12-12"),
    ]
    added = 0
    for amount, cat, note, d in demo:
        try:
            add_expense(amount, cat, note, d, db_path=db_path)
            added += 1
        except ValueError:
            continue
    return added

def cmd_add(args):
    try:
        new_id = add_expense(args.amount, args.category, args.note or "", args.date, db_path=args.db)
        print(f"✅ Đã thêm #{new_id}: {fmt_money(args.amount)} — {args.category} — {args.note or '(không ghi chú)'} ({args.date or date.today().isoformat()})")
    except ValueError as e:
        print(f"❌ {e}", file=sys.stderr)
        sys.exit(2)

def cmd_list(args):
    rows = list_expenses(args.limit, args.month, args.db)
    if not rows:
        print("Chưa có chi tiêu nào.")
        return
    print(f"\n{'ID':<5} {'Ngày':<12} {'Danh mục':<12} {'Số tiền':>14}  Ghi chú")
    print("-" * 84)
    total = 0
    for r in rows:
        print(f"{r[0]:<5} {r[4]:<12} {r[2]:<12} {fmt_money(r[1]):>14}  {r[3]}")
        total += r[1]
    print("-" * 84)
    print(f"Tổng ({len(rows)} mục): {fmt_money(total)}")

def cmd_report(args):
    rep = month_report(args.month, args.db)
    print(f"\n📊 Báo cáo tháng {rep['month']}")
    print("-" * 58)
    if not rep["by_category"]:
        print("Không có dữ liệu.")
        return
    for cat in rep["by_category"]:
        bar = "█" * int(cat["pct"] / 5)
        print(f"{cat['category']:<12} {fmt_money(cat['amount']):>14} ({cat['count']:>2} mục) {cat['pct']:>5.1f}% {bar}")
    print("-" * 58)
    print(f"Tổng cộng: {fmt_money(rep['total'])} — {rep['count']} mục")
    print(f"Trung bình/ngày: {fmt_money(rep['total'] / 30)}")
    if rep["budget"]:
        status = "✅ trong ngân sách" if rep["remaining"] >= 0 else "⚠️ VƯỢT ngân sách"
        print(f"Ngân sách: {fmt_money(rep['budget'])} → Còn {fmt_money(rep['remaining'])} — {status}")
    else:
        print("Chưa đặt ngân sách. Dùng: expense_cli budget YYYY-MM <số tiền>")

def cmd_budget(args):
    if args.amount is None:
        existing = get_budget(args.month, args.db)
        if existing is None:
            print(f"Chưa đặt ngân sách tháng {args.month}")
        else:
            print(f"Ngân sách {args.month}: {fmt_money(existing)}")
    else:
        try:
            set_budget(args.month, args.amount, args.db)
            print(f"✅ Đã đặt ngân sách tháng {args.month}: {fmt_money(args.amount)}")
        except ValueError as e:
            print(f"❌ {e}", file=sys.stderr)
            sys.exit(2)

def cmd_delete(args):
    if delete_expense(args.id, args.db):
        print("✅ Đã xóa")
    else:
        print("❌ Không tìm thấy ID", file=sys.stderr)
        sys.exit(2)

def cmd_export(args):
    if args.format == "csv":
        n = export_csv(args.output or "expenses.csv", args.db)
    else:
        n = export_json(args.output or "expenses.json", args.db)
    print(f"✅ Đã xuất {n} mục ra {args.output or 'expenses.' + args.format}")

def cmd_seed(args):
    n = seed(args.db)
    print(f"✅ Đã nạp {n} chi tiêu mẫu")

def build_parser():
    p = argparse.ArgumentParser(
        prog="expense_cli",
        description="💰 ExpenseCLI — quản lý chi tiêu cá nhân (SQLite)",
    )
    p.add_argument("--version", action="version", version=f"ExpenseCLI v{__version__}")
    p.add_argument("--db", metavar="PATH", default=None, help="đường dẫn file SQLite (mặc định ~/.expense_cli/expenses.db)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("add", help="thêm 1 khoản chi")
    sp.add_argument("amount", type=float, help="số tiền")
    sp.add_argument("category", choices=CATEGORIES, metavar="CATEGORY", help="danh mục")
    sp.add_argument("note", nargs="?", default="", help="ghi chú")
    sp.add_argument("--date", default=None, metavar="YYYY-MM-DD", help="ngày (mặc định: hôm nay)")
    sp.set_defaults(func=cmd_add)

    sp = sub.add_parser("list", help="xem danh sách chi tiêu")
    sp.add_argument("--limit", "-n", type=int, default=20, help="số mục tối đa (mặc định 20)")
    sp.add_argument("--month", "-m", default=None, metavar="YYYY-MM", help="lọc theo tháng")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("report", help="báo cáo theo tháng")
    sp.add_argument("--month", "-m", default=None, metavar="YYYY-MM", help="tháng (mặc định: tháng này)")
    sp.set_defaults(func=cmd_report)

    sp = sub.add_parser("budget", help="quản lý ngân sách theo tháng")
    sp.add_argument("--month", "-m", default=None, metavar="YYYY-MM", help="tháng (mặc định: tháng này)")
    sp.add_argument("amount", nargs="?", type=float, default=None, help="nếu truyền, đặt/cập nhật ngân sách")
    sp.set_defaults(func=cmd_budget)

    sp = sub.add_parser("delete", help="xóa một khoản chi")
    sp.add_argument("id", type=int, help="ID khoản chi")
    sp.set_defaults(func=cmd_delete)

    sp = sub.add_parser("export", help="xuất dữ liệu CSV/JSON")
    sp.add_argument("format", choices=["csv", "json"], help="định dạng")
    sp.add_argument("--output", "-o", default=None, help="file đích")
    sp.set_defaults(func=cmd_export)

    sp = sub.add_parser("seed", help="nạp dữ liệu mẫu (6 khoản chi)")
    sp.set_defaults(func=cmd_seed)

    return p

def main():
    parser = build_parser()
    args = parser.parse_args()
    # normalize month default
    if getattr(args, "month", None) is None and hasattr(args, "amount") is False:
        pass  # month may be None in list/delete — handled per command
    if args.cmd == "budget" and args.month is None:
        args.month = date.today().strftime("%Y-%m")
    if args.cmd == "report" and args.month is None:
        args.month = date.today().strftime("%Y-%m")
    if args.cmd == "list" and args.month is None and hasattr(args, "month"):
        pass  # list with no month = all
    args.func(args)

if __name__ == "__main__":
    main()
