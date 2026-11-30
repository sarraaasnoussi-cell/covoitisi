from datetime import datetime

from flask import render_template
from flask_login import login_required, current_user

from app.main import bp
from app.models import Trajet, Reservation


@bp.route("/")
def accueil():
    prochains = (
        Trajet.query.filter(
            Trajet.statut == "actif",
            Trajet.date_heure >= datetime.now(),
            Trajet.places_disponibles > 0,
        )
        .order_by(Trajet.date_heure)
        .limit(3)
        .all()
    )
    return render_template("accueil.html", prochains=prochains)


@bp.route("/tableau-de-bord")
@login_required
def tableau_de_bord():
    maintenant = datetime.now()

    # En tant que passager : réservations confirmées sur des trajets à venir
    reservations = (
        Reservation.query.join(Trajet)
        .filter(
            Reservation.passager_id == current_user.id,
            Reservation.statut == "confirmee",
            Trajet.statut == "actif",
            Trajet.date_heure >= maintenant,
        )
        .order_by(Trajet.date_heure)
        .all()
    )
    depense = sum(r.nb_places * r.trajet.prix for r in reservations)

    # En tant que conducteur : offres actives à venir
    offres = (
        Trajet.query.filter(
            Trajet.conducteur_id == current_user.id,
            Trajet.statut == "actif",
            Trajet.date_heure >= maintenant,
        )
        .order_by(Trajet.date_heure)
        .all()
    )
    passagers = sum(
        r.nb_places
        for t in offres
        for r in t.reservations
        if r.statut == "confirmee"
    )

    return render_template(
        "tableau_de_bord.html",
        reservations=reservations,
        offres=offres,
        depense=depense,
        passagers=passagers,
    )
