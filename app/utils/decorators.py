"""Reusable decorators for API routes."""
import functools

from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError


def api_error_handler(f):
    """
    Wraps an API route so any unhandled DB error returns a clean JSON 500
    instead of leaking a stack trace. Route-specific errors should still be
    handled explicitly inside the route — this is a safety net, not the
    primary error handling strategy.
    """

    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except SQLAlchemyError:
            from app.extensions import db

            db.session.rollback()
            return jsonify(error="A database error occurred. Please try again."), 500

    return wrapper
