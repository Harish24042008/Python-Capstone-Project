"""Application factory: configuration, logging and error handling."""
import logging
import os
import secrets
import sqlite3

from flask import Flask, render_template
from werkzeug.exceptions import HTTPException

from . import db
from .routes import bp


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
                      DATABASE=os.getenv("DATABASE", "expenses.db"))
    app.config.update(config or {})
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    db.init_app(app)
    app.register_blueprint(bp)

    @app.errorhandler(HTTPException)
    def http_error(e):
        return render_template("error.html", code=e.code, message=e.description), e.code

    @app.errorhandler(sqlite3.Error)
    def database_error(e):
        app.logger.exception("Database error")
        return render_template("error.html", code=500, message="Database error. Please try again."), 500

    return app
