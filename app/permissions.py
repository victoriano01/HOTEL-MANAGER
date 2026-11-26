from app import session


class DroitRefuse(ValueError):
    pass


PAGES_PAR_ROLE = {
    "Administrateur": ["Accueil", "Réservations", "Chambres", "Clients", "Paiements",
                       "Services", "Entretien", "Rapports", "Paramètres"],
    "Réceptionniste": ["Accueil", "Réservations", "Chambres", "Clients", "Paiements", "Services"],
    "Comptable": ["Accueil", "Réservations", "Paiements", "Rapports"],
    "Responsable d'étage": ["Accueil", "Chambres", "Entretien"],
    "Directeur": ["Accueil", "Réservations", "Chambres", "Paiements", "Rapports"],
}

ACTIONS = {
    "gerer_utilisateurs": ("Administrateur",),
    "gerer_clients": ("Administrateur", "Réceptionniste"),
    "gerer_chambres": ("Administrateur",),
    "gerer_reservations": ("Administrateur", "Réceptionniste"),
    "gerer_paiements": ("Administrateur", "Réceptionniste", "Comptable"),
    "gerer_consommations": ("Administrateur", "Réceptionniste"),
    "gerer_entretien": ("Administrateur", "Responsable d'étage"),
    "sauvegarder": ("Administrateur",),
    "imprimer_facture": ("Administrateur", "Réceptionniste", "Comptable"),
    "voir_recettes": ("Administrateur", "Directeur", "Comptable"),
    "gerer_services": ("Administrateur", "Réceptionniste"),
    "voir_rapports": ("Administrateur", "Directeur", "Comptable"),
}


def pages_autorisees(role):
    return PAGES_PAR_ROLE.get(role, ["Accueil"])


def exiger(action):
    role = session.utilisateur["role"]
    if role not in ACTIONS.get(action, ()):
        raise DroitRefuse("Vous n'avez pas le droit d'effectuer cette action.")

def a_le_droit(action):
    return session.utilisateur["role"] in ACTIONS.get(action, ())