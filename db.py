"""Database connection and queries."""
import sqlite3

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner TEXT NOT NULL,
    spent_on TEXT NOT NULL,
    category TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    note TEXT NOT NULL DEFAULT ''
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        get_db().executescript(SCHEMA)


def add(owner, expense):
    with get_db() as conn:
        conn.execute("INSERT INTO expenses (owner, spent_on, category, amount_paise, note) "
                     "VALUES (?, ?, ?, ?, ?)", (owner, *expense))


def delete(owner, expense_id):
    with get_db() as conn:
        return conn.execute("DELETE FROM expenses WHERE id = ? AND owner = ?",
                            (expense_id, owner)).rowcount


def all_for(owner):
    return get_db().execute("SELECT * FROM expenses WHERE owner = ? ORDER BY spent_on DESC, id DESC",
                            (owner,)).fetchall()


def totals(owner):
    return get_db().execute("SELECT category, SUM(amount_paise) AS total FROM expenses "
                            "WHERE owner = ? GROUP BY category ORDER BY total DESC", (owner,)).fetchall()
