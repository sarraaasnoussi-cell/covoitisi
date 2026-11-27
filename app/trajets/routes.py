from datetime import datetime

from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app import db
from app.trajets import bp
from app.trajets.forms import TrajetForm
from app.models import Trajet


@bp.route("/publier", methods=["GET", "POST"])
@login_required
def publier():
    form = TrajetForm()
    if form.validate_on_submit():
        trajet = Trajet(
            ville_depart=form.ville_depart.data.strip(),
            ville_arrivee=form.ville_arrivee.data.strip(),
            date_heure=form.date_heure.data,
            places_totales=form.places_totales.data,
            places_disponibles=form.places_totales.data,
            prix=form.prix.data,
            conducteur_id=current_user.id,
        )
        db.session.add(trajet)
        db.session.commit()
        flash("Votre offre a été publiée.", "success")
        return redirect(url_for("trajets.detail", trajet_id=trajet.id))
    return render_template("publier.html", form=form)


@bp.route("/")
def liste():
    depart = request.args.get("depart", "").strip()
    arrivee = request.args.get("arrivee", "").strip()
    date = request.args.get("date", "").strip()

    requete = Trajet.query.filter(
        Trajet.statut == "actif", Trajet.date_heure >= datetime.now()
    )
    if depart:
        requete = requete.filter(Trajet.ville_depart.ilike(f"%{depart}%"))
    if arrivee:
        requete = requete.filter(Trajet.ville_arrivee.ilike(f"%{arrivee}%"))
    if date:
        try:
            jour = datetime.strptime(date, "%Y-%m-%d")
            fin = jour.replace(hour=23, minute=59, second=59)
            requete = requete.filter(Trajet.date_heure.between(jour, fin))
        except ValueError:
            flash("Date de recherche invalide.", "warning")

    trajets = requete.order_by(Trajet.date_heure).all()
    return render_template(
        "liste_trajets.html", trajets=trajets, depart=depart, arrivee=arrivee, date=date
    )


@bp.route("/<int:trajet_id>")
def detail(trajet_id):
    trajet = db.get_or_404(Trajet, trajet_id)
    return render_template("detail_trajet.html", trajet=trajet)


@bp.route("/<int:trajet_id>/modifier", methods=["GET", "POST"])
@login_required
def modifier(trajet_id):
    trajet = db.get_or_404(Trajet, trajet_id)
    if trajet.conducteur_id != current_user.id:
        abort(403)
    form = TrajetForm(obj=trajet)
    if form.validate_on_submit():
        reservees = trajet.places_totales - trajet.places_disponibles
        if form.places_totales.data < reservees:
            flash(f"Impossible : {reservees} place(s) sont déjà réservées.", "danger")
        else:
            trajet.ville_depart = form.ville_depart.data.strip()
            trajet.ville_arrivee = form.ville_arrivee.data.strip()
            trajet.date_heure = form.date_heure.data
            trajet.places_totales = form.places_totales.data
            trajet.places_disponibles = form.places_totales.data - reservees
            trajet.prix = form.prix.data
            db.session.commit()
            flash("Offre modifiée.", "success")
            return redirect(url_for("trajets.detail", trajet_id=trajet.id))
    return render_template("modifier_trajet.html", form=form, trajet=trajet)


@bp.route("/<int:trajet_id>/annuler", methods=["POST"])
@login_required
def annuler(trajet_id):
    trajet = db.get_or_404(Trajet, trajet_id)
    if trajet.conducteur_id != current_user.id:
        abort(403)
    trajet.statut = "annule"
    for reservation in trajet.reservations:
        if reservation.statut == "confirmee":
            reservation.statut = "annulee"
    db.session.commit()
    flash("Offre annulée. Les réservations associées ont été annulées.", "info")
    return redirect(url_for("trajets.liste"))