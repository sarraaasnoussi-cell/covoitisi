from functools import wraps

from flask import render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from app import db
from app.admin import bp
from app.models import Utilisateur, Trajet, Reservation


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated


@bp.route("/")
@admin_required
def index():
    return redirect(url_for("admin.utilisateurs"))


@bp.route("/utilisateurs")
@admin_required
def utilisateurs():
    liste = Utilisateur.query.order_by(Utilisateur.id).all()
    return render_template("admin_utilisateurs.html", utilisateurs=liste)


@bp.route("/utilisateurs/<int:user_id>/bloquer", methods=["POST"])
@admin_required
def bloquer(user_id):
    utilisateur = db.get_or_404(Utilisateur, user_id)
    if utilisateur.id == current_user.id:
        flash("Vous ne pouvez pas bloquer votre propre compte.", "danger")
    else:
        utilisateur.actif = not utilisateur.actif
        db.session.commit()
        etat = "débloqué" if utilisateur.actif else "bloqué"
        flash(f"Utilisateur {utilisateur.nom} {etat}.", "info")
    return redirect(url_for("admin.utilisateurs"))


@bp.route("/utilisateurs/<int:user_id>/supprimer", methods=["POST"])
@admin_required
def supprimer_utilisateur(user_id):
    utilisateur = db.get_or_404(Utilisateur, user_id)
    if utilisateur.id == current_user.id:
        flash("Vous ne pouvez pas supprimer votre propre compte.", "danger")
        return redirect(url_for("admin.utilisateurs"))
    # Suppression de ses réservations, de ses trajets et des réservations sur ses trajets
    for reservation in list(utilisateur.reservations):
        if reservation.statut == "confirmee":
            reservation.trajet.places_disponibles += reservation.nb_places
        db.session.delete(reservation)
    for trajet in list(utilisateur.trajets):
        for reservation in list(trajet.reservations):
            db.session.delete(reservation)
        db.session.delete(trajet)
    db.session.delete(utilisateur)
    db.session.commit()
    flash("Utilisateur supprimé.", "info")
    return redirect(url_for("admin.utilisateurs"))


@bp.route("/trajets")
@admin_required
def trajets():
    liste = Trajet.query.order_by(Trajet.date_heure.desc()).all()
    return render_template("admin_trajets.html", trajets=liste)


@bp.route("/trajets/<int:trajet_id>/supprimer", methods=["POST"])
@admin_required
def supprimer_trajet(trajet_id):
    trajet = db.get_or_404(Trajet, trajet_id)
    for reservation in list(trajet.reservations):
        db.session.delete(reservation)
    db.session.delete(trajet)
    db.session.commit()
    flash("Offre supprimée.", "info")
    return redirect(url_for("admin.trajets"))