from datetime import datetime


def peut_reserver(trajet, utilisateur, nb_places):
    if trajet.statut != "actif":
        return False, "Cette offre n'est plus disponible."
    if trajet.conducteur_id == utilisateur.id:
        return False, "Vous ne pouvez pas réserver votre propre offre."
    if trajet.date_heure < datetime.now():
        return False, "Ce trajet est déjà passé."
    if nb_places < 1 or nb_places > trajet.places_disponibles:
        return False, "Nombre de places invalide ou insuffisant."
    return True, ""