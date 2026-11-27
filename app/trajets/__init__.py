from flask import Blueprint

bp = Blueprint("trajets", __name__)

from app.trajets import routes  # noqa: E402,F401