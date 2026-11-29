from app.models import Utilisateur


def test_mot_de_passe_est_hache(creer_utilisateur):
    utilisateur = creer_utilisateur(mot_de_passe="secret123")
    assert utilisateur.mot_de_passe_hash != "secret123"
    assert utilisateur.verifier_mot_de_passe("secret123")
    assert not utilisateur.verifier_mot_de_passe("autre-mot-de-passe")


def test_connexion_refusee_mauvais_mot_de_passe(client, creer_utilisateur):
    creer_utilisateur(email="a@example.com", mot_de_passe="secret123")
    reponse = client.post(
        "/auth/connexion",
        data={"email": "a@example.com", "mot_de_passe": "faux-mot-de-passe"},
        follow_redirects=True,
    )
    assert "incorrect" in reponse.data.decode("utf-8")
    assert "Déconnexion" not in reponse.data.decode("utf-8")


def test_connexion_reussie(client, creer_utilisateur):
    creer_utilisateur(email="a@example.com", mot_de_passe="secret123")
    reponse = client.post(
        "/auth/connexion",
        data={"email": "a@example.com", "mot_de_passe": "secret123"},
        follow_redirects=True,
    )
    assert "Déconnexion" in reponse.data.decode("utf-8")


def test_utilisateur_bloque_ne_peut_pas_se_connecter(client, creer_utilisateur):
    creer_utilisateur(email="bloque@example.com", mot_de_passe="secret123", actif=False)
    reponse = client.post(
        "/auth/connexion",
        data={"email": "bloque@example.com", "mot_de_passe": "secret123"},
        follow_redirects=True,
    )
    assert "bloqué" in reponse.data.decode("utf-8")
    assert "Déconnexion" not in reponse.data.decode("utf-8")


def test_email_deja_utilise(client, creer_utilisateur):
    creer_utilisateur(email="a@example.com")
    client.post(
        "/auth/inscription",
        data={
            "nom": "Autre",
            "email": "a@example.com",
            "telephone": "",
            "mot_de_passe": "secret123",
            "confirmation": "secret123",
        },
    )
    assert Utilisateur.query.filter_by(email="a@example.com").count() == 1


def test_page_admin_interdite_a_un_utilisateur_normal(client, creer_utilisateur):
    creer_utilisateur(email="a@example.com", mot_de_passe="secret123")
    client.post("/auth/connexion", data={"email": "a@example.com", "mot_de_passe": "secret123"})
    reponse = client.get("/admin/utilisateurs")
    assert reponse.status_code == 403