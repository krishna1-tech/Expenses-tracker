"""
database.py
All SQL operations for the Expense Tracker (SQLite).
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "expenses.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    description      TEXT    NOT NULL,
    amount           REAL    NOT NULL,
    date             TEXT    NOT NULL,
    category         TEXT    NOT NULL,
    auto_categorized INTEGER NOT NULL DEFAULT 1,
    is_unusual       INTEGER NOT NULL DEFAULT 0
);
"""

def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with _conn() as c:
        c.execute(SCHEMA)

def insert(description, amount, date, category, auto_cat, unusual):
    with _conn() as c:
        c.execute(
            "INSERT INTO expenses (description,amount,date,category,auto_categorized,is_unusual)"
            " VALUES (?,?,?,?,?,?)",
            (description, amount, date, category, int(auto_cat), int(unusual))
        )

def delete(eid):
    with _conn() as c:
        c.execute("DELETE FROM expenses WHERE id=?", (eid,))

def all_expenses():
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM expenses ORDER BY date DESC, id DESC")]

def category_history(category):
    with _conn() as c:
        rows = c.execute("SELECT amount FROM expenses WHERE category=?", (category,)).fetchall()
    return [r["amount"] for r in rows]

def by_category():
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT category, SUM(amount) as total, COUNT(*) as count"
            " FROM expenses GROUP BY category ORDER BY total DESC")]

def by_month():
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT strftime('%Y-%m', date) as month, SUM(amount) as total, COUNT(*) as cnt"
            " FROM expenses GROUP BY month ORDER BY month DESC")]

def totals():
    with _conn() as c:
        return dict(c.execute(
            "SELECT COALESCE(SUM(amount),0) as total, COUNT(*) as count FROM expenses"
        ).fetchone())
