import getpass

from app import create_app, db
from app.models import Utilisateur

app = create_app()

with app.app_context():
    nom = input("Nom de l'administrateur : ").strip()
    email = input("Email : ").strip().lower()
    mot_de_passe = getpass.getpass("Mot de passe (6 caractères minimum) : ")

    if len(mot_de_passe) < 6:
        print("Mot de passe trop court.")
    elif Utilisateur.query.filter_by(email=email).first():
        print("Cet email existe déjà.")
    else:
        admin = Utilisateur(nom=nom, email=email, role="admin")
        admin.set_mot_de_passe(mot_de_passe)
        db.session.add(admin)
        db.session.commit()
        print("Compte administrateur créé.")