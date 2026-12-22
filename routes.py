"""Web pages and actions."""
import csv
import io
import logging
import secrets
from datetime import date

from flask import Blueprint, Response, abort, flash, redirect, render_template, request, session, url_for

from . import db
from .validation import CATEGORIES, parse_expense

bp = Blueprint("main", __name__)
log = logging.getLogger(__name__)


@bp.before_request
def visitor_and_csrf():
    """Give each browser its own data and protect form submissions."""
    session.permanent = True
    session.setdefault("owner", secrets.token_hex(16))
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
        abort(400, "Form expired. Reload the page and try again.")


@bp.get("/")
def index():
    owner = session["owner"]
    totals = db.totals(owner)
    return render_template("index.html", expenses=db.all_for(owner), totals=totals,
                           grand=sum(r["total"] for r in totals),
                           categories=CATEGORIES, today=date.today().isoformat())


@bp.post("/add")
def add():
    try:
        db.add(session["owner"], parse_expense(request.form))
        log.info("Expense added")
        flash("Expense added.")
    except ValueError as e:
        log.warning("Rejected input: %s", e)
        flash(str(e))
    return redirect(url_for("main.index"))


@bp.post("/delete/<int:expense_id>")
def delete(expense_id):
    if not db.delete(session["owner"], expense_id):
        abort(404, "Expense not found.")
    log.info("Expense %s deleted", expense_id)
    return redirect(url_for("main.index"))


@bp.get("/export.csv")
def export():
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["date", "category", "amount", "note"])
    for r in db.all_for(session["owner"]):
        note = r["note"]
        if note.startswith(("=", "+", "-", "@")):
            note = "'" + note  # stop spreadsheets running it as a formula
        writer.writerow([r["spent_on"], r["category"], f"{r['amount_paise'] / 100:.2f}", note])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=expenses.csv"})
