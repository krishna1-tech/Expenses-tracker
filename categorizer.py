"""
app.py  —  AI-Based Personal Finance & Expense Tracker
Run:  pip install flask  then  python app.py
Open: http://127.0.0.1:5000
"""
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
import database as db, categorizer as cat

app = Flask(__name__)

@app.route("/")
def index():
    expenses       = db.all_expenses()
    cat_summary    = db.by_category()
    month_summary  = db.by_month()
    total          = db.totals()
    this_month     = datetime.now().strftime("%Y-%m")
    month_total    = next((r["total"] for r in month_summary if r["month"] == this_month), 0)
    flagged        = sum(1 for e in expenses if e["is_unusual"])
    categories     = list(cat.CATEGORY_RULES.keys()) + ["Other"]
    today          = datetime.now().strftime("%Y-%m-%d")
    return render_template("index.html",
        expenses=expenses, cat_summary=cat_summary,
        month_summary=month_summary, total=total,
        month_total=month_total, flagged=flagged,
        categories=categories, today=today)

@app.route("/add", methods=["POST"])
def add():
    desc     = request.form["description"].strip()
    amount   = float(request.form["amount"])
    date     = request.form["date"]
    manual   = request.form.get("category", "").strip()
    category = manual if manual else cat.categorize(desc)
    auto     = not bool(manual)
    history  = db.category_history(category)
    unusual  = cat.is_unusual(amount, history)
    db.insert(desc, amount, date, category, auto, unusual)
    return redirect(url_for("index"))

@app.route("/delete/<int:eid>", methods=["POST"])
def delete(eid):
    db.delete(eid)
    return redirect(url_for("index"))

if __name__ == "__main__":
    db.init_db()
    # Seed demo data if empty
    if not db.all_expenses():
        seeds = [
            ("Zomato biryani order",    480,  "2026-06-28", ""),
            ("Uber to college",         160,  "2026-06-27", ""),
            ("Electricity bill",        1450, "2026-06-20", ""),
            ("Amazon headphones",       2200, "2026-06-18", ""),
            ("Netflix subscription",    199,  "2026-06-10", ""),
            ("Swiggy pizza x2",         960,  "2026-06-25", ""),  # unusual food
            ("Metro recharge",          300,  "2026-06-22", ""),
            ("Apollo pharmacy",         540,  "2026-06-15", ""),
        ]
        for desc, amt, d, manual in seeds:
            category = manual if manual else cat.categorize(desc)
            history  = db.category_history(category)
            unusual  = cat.is_unusual(amt, history)
            db.insert(desc, amt, d, category, True, unusual)
    app.run(debug=True)
