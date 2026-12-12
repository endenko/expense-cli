# 💰 ExpenseCLI

> Quản lý chi tiêu cá nhân qua dòng lệnh — Python thuần, SQLite, 0 dependency.

[![CI](https://github.com/YOUR-USER/expense-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR-USER/expense-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)

## ✨ Tính năng
- **CRUD chi tiêu**: thêm / xem / xóa, có validation (số tiền, danh mục, ngày)
- **Báo cáo tháng** theo danh mục, % tổng, trung bình/ngày, thanh bar trực quan
- **Budget / ngân sách** theo tháng, cảnh báo vượt ngân sách
- **Export CSV/JSON** — xuất dữ liệu để backup / phân tích
- **Seed dữ liệu mẫu** một lệnh để bắt đầu ngay
- **SQLite** lưu trữ (mặc định `~/.expense_cli/expenses.db`, tuỳ chỉnh bằng `--db`)
- **Package installable**: `pip install .` → dùng `expense_cli`

## 🚀 Cài đặt & sử dụng
```bash
# chạy trực tiếp từ source
python3 expense.py --help

# hoặc cài hệ thống
pip install .
expense_cli --version
```

## 📋 Lệnh
| Lệnh | Mô tả |
|---|---|
| `add <tiền> <danh mục> [ghi chú] [--date YYYY-MM-DD]` | Thêm khoản chi |
| `list [--limit N] [--month YYYY-MM]` | Xem danh sách |
| `report [--month YYYY-MM]` | Báo cáo chi tiêu |
| `budget [--month YYYY-MM] [số tiền]` | Xem/đặt ngân sách |
| `delete <ID>` | Xóa khoản chi |
| `export csv\|json [--output file]` | Xuất dữ liệu |
| `seed` | Nạp dữ liệu mẫu |

Danh mục: Ăn uống, Đi lại, Mua sắm, Giải trí, Hóa đơn, Sức khỏe, Khác

## 🧪 Test
```bash
python3 -m unittest discover tests -v
```
**13 test** qua unittest (add/validate/report/budget/delete/export/JSON/CSV), chạy trên CI (Python 3.9 & 3.12).

## 📁 Cấu trúc
```
expense-cli/
├── expense.py           # Enterprise wrapper cho python3 expense.py
├── expense_cli/
│   ├── __init__.py      # public API
│   ├── db.py            # SQLite layer (pure functions)
│   ├── cli.py           # argparse entry point
│   └── __main__.py      # python -m expense_cli
├── tests/test_expense.py
├── pyproject.toml
└── README.md
```

## 🛠️ Công nghệ
Python 3.9+ • SQLite • unittest • argparse. Không dependency ngoài.

## 📄 License
MIT
