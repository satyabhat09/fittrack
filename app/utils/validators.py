"""Small validation helpers shared across blueprints/API routes."""
from datetime import datetime


def parse_iso_date(value):
    """Returns a date object or None if value is falsy/invalid."""
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def clamp(value, low, high):
    return max(low, min(high, value))
