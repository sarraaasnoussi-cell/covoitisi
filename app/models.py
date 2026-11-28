from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db, login_manager


class Utilisateur(UserMixin, db.Model):
    __tablename__ = "utilisateur"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mot_de_passe_hash = db.Column(db.String(256), nullable=False)
    telephone = db.Column(db.String(20))
    role = db.Column(db.String(20), default="utilisateur", nullable=False)
    actif = db.Column(db.Boolean, default=True, nullable=False)

    trajets = db.relationship("Trajet", backref="conducteur", lazy=True)
    reservations = db.relationship("Reservation", backref="passager", lazy=True)

    def set_mot_de_passe(self, mot_de_passe):
        self.mot_de_passe_hash = generate_password_hash(mot_de_passe)

    def verifier_mot_de_passe(self, mot_de_passe):
        return check_password_hash(self.mot_de_passe_hash, mot_de_passe)

    @property
    def is_active(self):
        # Flask-Login refuse la connexion d'un utilisateur bloqué
        return self.actif


class Trajet(db.Model):
    __tablename__ = "trajet"

    id = db.Column(db.Integer, primary_key=True)
    ville_depart = db.Column(db.String(80), nullable=False)
    ville_arrivee = db.Column(db.String(80), nullable=False)
    date_heure = db.Column(db.DateTime, nullable=False)
    places_totales = db.Column(db.Integer, nullable=False)
    places_disponibles = db.Column(db.Integer, nullable=False)
    prix = db.Column(db.Float, nullable=False, default=0)
    statut = db.Column(db.String(20), default="actif", nullable=False)
    conducteur_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"), nullable=False)

    reservations = db.relationship("Reservation", backref="trajet", lazy=True)


class Reservation(db.Model):
    __tablename__ = "reservation"

    id = db.Column(db.Integer, primary_key=True)
    nb_places = db.Column(db.Integer, nullable=False)
    statut = db.Column(db.String(20), default="confirmee", nullable=False)
    date_reservation = db.Column(db.DateTime, default=datetime.now, nullable=False)
    trajet_id = db.Column(db.Integer, db.ForeignKey("trajet.id"), nullable=False)
    passager_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"), nullable=False)


@login_manager.user_loader
def charger_utilisateur(user_id):
    return db.session.get(Utilisateur, int(user_id))

@login_manager.user_loader
def charger_utilisateur(user_id):
    utilisateur = db.session.get(Utilisateur, int(user_id))
    if utilisateur is not None and not utilisateur.actif:
        return None
    return utilisateur
