"""Turn raw form input into a clean expense, or raise ValueError."""
from datetime import date
from decimal import Decimal, InvalidOperation

CATEGORIES = ("Food", "Travel", "Bills", "Study", "Shopping", "Other")


def parse_expense(form):
    try:
        spent_on = date.fromisoformat(form.get("spent_on", "")).isoformat()
    except ValueError:
        raise ValueError("Enter a valid date.")
    category = form.get("category", "")
    if category not in CATEGORIES:
        raise ValueError("Choose a category from the list.")
    try:
        amount = Decimal(form.get("amount", ""))
    except InvalidOperation:
        raise ValueError("Amount must be a number.")
    if not amount.is_finite() or not 0 < amount <= 10_000_000 or amount != round(amount, 2):
        raise ValueError("Amount must be positive, at most 1 crore, with up to 2 decimals.")
    note = form.get("note", "").strip()[:100]
    return spent_on, category, int(amount * 100), note
