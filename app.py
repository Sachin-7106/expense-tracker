"""Expense Tracker: Flask back end with a small JSON API and SQLite storage."""
import os
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import Flask, jsonify, render_template, request

CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Health", "Education", "Other"]


def create_app(db_path=None):
    app = Flask(__name__)
    db_path = Path(db_path or os.environ.get("DB_PATH", "data/expenses.db"))
    db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    with closing(connect()) as conn, conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS expenses (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   paise INTEGER NOT NULL,
                   category TEXT NOT NULL,
                   spent_on TEXT NOT NULL
               )"""
        )

    @app.get("/")
    def home():
        return render_template(
            "index.html",
            categories=CATEGORIES,
            version=os.environ.get("APP_VERSION", "local"),
        )

    @app.get("/api/expenses")
    def list_expenses():
        month = request.args.get("month", "")  # "YYYY-MM", empty means all
        where, params = ("WHERE substr(spent_on, 1, 7) = ?", [month]) if month else ("", [])
        with closing(connect()) as conn:
            rows = conn.execute(
                f"SELECT * FROM expenses {where} ORDER BY spent_on DESC, id DESC", params
            ).fetchall()
            monthly = conn.execute(
                "SELECT substr(spent_on, 1, 7) AS month, SUM(paise) AS paise "
                "FROM expenses GROUP BY month ORDER BY month DESC"
            ).fetchall()

        by_category = {}
        for row in rows:
            by_category[row["category"]] = by_category.get(row["category"], 0) + row["paise"]

        return jsonify(
            expenses=[
                {
                    "id": r["id"],
                    "title": r["title"],
                    "amount": r["paise"] / 100,
                    "category": r["category"],
                    "date": r["spent_on"],
                }
                for r in rows
            ],
            total=sum(r["paise"] for r in rows) / 100,
            by_category={k: v / 100 for k, v in sorted(by_category.items(), key=lambda i: -i[1])},
            by_month={r["month"]: r["paise"] / 100 for r in monthly},
        )

    @app.post("/api/expenses")
    def add_expense():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Send the expense as JSON."), 400

        title = str(data.get("title", "")).strip()
        if not title or len(title) > 100:
            return jsonify(error="Title is required (up to 100 characters)."), 400

        try:
            amount = Decimal(str(data.get("amount", "")))
            if not amount.is_finite() or not Decimal("0.01") <= amount <= Decimal("10000000"):
                raise InvalidOperation
        except InvalidOperation:
            return jsonify(error="Amount must be between 0.01 and 1,00,00,000."), 400

        category = data.get("category")
        if category not in CATEGORIES:
            return jsonify(error="Choose a category from the list."), 400

        try:
            spent_on = date.fromisoformat(str(data.get("date", ""))).isoformat()
        except ValueError:
            return jsonify(error="Enter a valid date."), 400

        with closing(connect()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO expenses (title, paise, category, spent_on) VALUES (?, ?, ?, ?)",
                (title, int(round(amount * 100)), category, spent_on),
            )
        return jsonify(id=cursor.lastrowid), 201

    @app.delete("/api/expenses/<int:expense_id>")
    def delete_expense(expense_id):
        with closing(connect()) as conn, conn:
            deleted = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,)).rowcount
        if not deleted:
            return jsonify(error="Expense not found."), 404
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
