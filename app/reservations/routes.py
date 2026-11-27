from flask import redirect, url_for, flash, request, abort, render_template
from flask_login import login_required, current_user

from app import db
from app.reservations import bp
from app.reservations.regles import peut_reserver
from app.models import Trajet, Reservation


@bp.route("/reserver/<int:trajet_id>", methods=["POST"])
@login_required
def reserver(trajet_id):
    trajet = db.get_or_404(Trajet, trajet_id)
    try:
        nb_places = int(request.form.get("nb_places", 0))
    except ValueError:
        nb_places = 0

    ok, message = peut_reserver(trajet, current_user, nb_places)
    if not ok:
        flash(message, "danger")
        return redirect(url_for("trajets.detail", trajet_id=trajet.id))

    # Création de la réservation et décrémentation dans la même transaction
    reservation = Reservation(
        nb_places=nb_places, trajet_id=trajet.id, passager_id=current_user.id
    )
    trajet.places_disponibles -= nb_places
    db.session.add(reservation)
    db.session.commit()
    flash(f"Réservation confirmée : {nb_places} place(s).", "success")
    return redirect(url_for("reservations.mes_reservations"))


@bp.route("/annuler/<int:reservation_id>", methods=["POST"])
@login_required
def annuler(reservation_id):
    reservation = db.get_or_404(Reservation, reservation_id)
    if reservation.passager_id != current_user.id:
        abort(403)
    if reservation.statut != "confirmee":
        flash("Cette réservation est déjà annulée.", "warning")
    else:
        reservation.statut = "annulee"
        reservation.trajet.places_disponibles += reservation.nb_places
        db.session.commit()
        flash("Réservation annulée, les places ont été libérées.", "info")
    return redirect(url_for("reservations.mes_reservations"))


@bp.route("/mes-reservations")
@login_required
def mes_reservations():
    reservations = (
        Reservation.query.filter_by(passager_id=current_user.id)
        .order_by(Reservation.date_reservation.desc())
        .all()
    )
    return render_template("mes_reservations.html", reservations=reservations)


@bp.route("/mes-trajets")
@login_required
def mes_trajets():
    trajets = (
        Trajet.query.filter_by(conducteur_id=current_user.id)
        .order_by(Trajet.date_heure.desc())
        .all()
    )
    return render_template("mes_trajets.html", trajets=trajets)