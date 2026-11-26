from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user

from app import db
from app.auth import bp
from app.auth.forms import InscriptionForm, ConnexionForm
from app.models import Utilisateur


@bp.route("/inscription", methods=["GET", "POST"])
def inscription():
    if current_user.is_authenticated:
        return redirect(url_for("main.accueil"))
    form = InscriptionForm()
    if form.validate_on_submit():
        utilisateur = Utilisateur(
            nom=form.nom.data,
            email=form.email.data.lower(),
            telephone=form.telephone.data,
        )
        utilisateur.set_mot_de_passe(form.mot_de_passe.data)
        db.session.add(utilisateur)
        db.session.commit()
        flash("Compte créé avec succès. Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.connexion"))
    return render_template("inscription.html", form=form)


@bp.route("/connexion", methods=["GET", "POST"])
def connexion():
    if current_user.is_authenticated:
        return redirect(url_for("main.accueil"))
    form = ConnexionForm()
    if form.validate_on_submit():
        utilisateur = Utilisateur.query.filter_by(email=form.email.data.lower()).first()
        if utilisateur is None or not utilisateur.verifier_mot_de_passe(form.mot_de_passe.data):
            flash("Email ou mot de passe incorrect.", "danger")
        elif not utilisateur.actif:
            flash("Votre compte a été bloqué par l'administrateur.", "danger")
        else:
            login_user(utilisateur)
            flash("Connexion réussie.", "success")
            suivant = request.args.get("next")
            if suivant and suivant.startswith("/") and not suivant.startswith("//"):
                return redirect(suivant)
            return redirect(url_for("main.accueil"))
    return render_template("connexion.html", form=form)


@bp.route("/deconnexion")
def deconnexion():
    logout_user()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("main.accueil"))