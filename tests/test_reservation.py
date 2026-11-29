from datetime import timedelta

from app import db
from app.models import Reservation
from app.reservations.regles import peut_reserver


def preparer(creer_utilisateur, creer_trajet, **options):
    conducteur = creer_utilisateur(nom="Conducteur", email="conducteur@example.com")
    passager = creer_utilisateur(nom="Passager", email="passager@example.com")
    trajet = creer_trajet(conducteur, **options)
    return conducteur, passager, trajet


def connecter(client, email, mot_de_passe="secret123"):
    return client.post("/auth/connexion", data={"email": email, "mot_de_passe": mot_de_passe})


# --- Règles métier (fonction peut_reserver) ---

def test_reservation_valide(creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet)
    ok, message = peut_reserver(trajet, passager, 2)
    assert ok is True


def test_plus_de_places_que_disponible(creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet, places=3)
    ok, message = peut_reserver(trajet, passager, 4)
    assert ok is False


def test_reserver_sa_propre_offre(creer_utilisateur, creer_trajet):
    conducteur, _, trajet = preparer(creer_utilisateur, creer_trajet)
    ok, message = peut_reserver(trajet, conducteur, 1)
    assert ok is False


def test_trajet_passe(creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(
        creer_utilisateur, creer_trajet, decalage=timedelta(days=-1)
    )
    ok, message = peut_reserver(trajet, passager, 1)
    assert ok is False


def test_zero_place(creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet)
    ok, message = peut_reserver(trajet, passager, 0)
    assert ok is False


# --- Parcours complet via l'application ---

def test_reservation_decremente_les_places(client, creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet, places=3)
    trajet_id = trajet.id
    connecter(client, "passager@example.com")
    client.post(f"/reservations/reserver/{trajet_id}", data={"nb_places": 2})
    db.session.refresh(trajet)
    assert trajet.places_disponibles == 1
    assert Reservation.query.count() == 1


def test_pas_de_surreservation(client, creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet, places=3)
    trajet_id = trajet.id
    connecter(client, "passager@example.com")
    client.post(f"/reservations/reserver/{trajet_id}", data={"nb_places": 2})
    client.post(f"/reservations/reserver/{trajet_id}", data={"nb_places": 2})
    db.session.refresh(trajet)
    assert trajet.places_disponibles == 1
    assert Reservation.query.count() == 1


def test_annulation_libere_les_places(client, creer_utilisateur, creer_trajet):
    _, passager, trajet = preparer(creer_utilisateur, creer_trajet, places=3)
    trajet_id = trajet.id
    connecter(client, "passager@example.com")
    client.post(f"/reservations/reserver/{trajet_id}", data={"nb_places": 2})
    reservation_id = Reservation.query.first().id
    client.post(f"/reservations/annuler/{reservation_id}")
    db.session.refresh(trajet)
    assert trajet.places_disponibles == 3


