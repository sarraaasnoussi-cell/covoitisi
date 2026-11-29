from datetime import datetime, timedelta

import pytest

from app import create_app, db
from app.models import Utilisateur, Trajet
from config import Config


class ConfigTest(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "cle-de-test"


@pytest.fixture
def app():
    app = create_app(ConfigTest)
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def creer_utilisateur(app):
    def _creer(nom="Test", email="test@example.com", mot_de_passe="secret123",
               role="utilisateur", actif=True):
        utilisateur = Utilisateur(nom=nom, email=email, role=role, actif=actif)
        utilisateur.set_mot_de_passe(mot_de_passe)
        db.session.add(utilisateur)
        db.session.commit()
        return utilisateur
    return _creer


@pytest.fixture
def creer_trajet(app):
    def _creer(conducteur, places=3, decalage=timedelta(days=2)):
        trajet = Trajet(
            ville_depart="Tunis",
            ville_arrivee="Sousse",
            date_heure=datetime.now() + decalage,
            places_totales=places,
            places_disponibles=places,
            prix=10,
            conducteur_id=conducteur.id,
        )
        db.session.add(trajet)
        db.session.commit()
        return trajet
    return _creer