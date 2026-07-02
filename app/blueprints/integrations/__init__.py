from flask import Blueprint

integrations_bp = Blueprint("integrations", __name__, url_prefix="/integrations")

from app.blueprints.integrations import routes  # noqa: E402, F401
