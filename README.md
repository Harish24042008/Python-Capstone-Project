# Expense Tracker

Flask + SQLite web app to record expenses, see totals by category and export CSV.

## Architecture
```
Browser -> routes.py -> validation.py
                     -> db.py -> SQLite
```
| File | Role |
|---|---|
| app/__init__.py | App factory, logging, error handlers |
| app/routes.py | Pages, CSRF check, per-browser data |
| app/validation.py | Input checks |
| app/db.py | Schema and queries |
| tests/ | Automated tests |

## Database schema: `expenses`
| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key |
| owner | TEXT | Random ID kept in the browser session |
| spent_on | TEXT | ISO date |
| category | TEXT | From a fixed list |
| amount_paise | INTEGER | Greater than 0; integers avoid rounding errors |
| note | TEXT | Up to 100 characters |

## Setup
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                  # http://127.0.0.1:5000
python -m pytest -v
```

## Deploy (Render)
- Build: `pip install -r requirements.txt`
- Start: `gunicorn run:app`
- Environment variable: `SECRET_KEY` = a long random string

## Limitations
Demo app: no accounts, so clearing cookies loses access to your entries. On hosts with temporary storage, the database resets on restart or redeploy.
