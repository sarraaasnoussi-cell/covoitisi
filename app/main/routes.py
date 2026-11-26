from flask import render_template

from app.main import bp


@bp.route("/")
def accueil():
    return render_template("accueil.html")