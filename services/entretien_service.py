from datetime import datetime

from repositories.entretien_repository import EntretienRepository
from app.permissions import exiger
TYPES = ("nettoyage", "maintenance")


class EntretienService:
    def __init__(self):
        self.repo = EntretienRepository()

    def lister_taches(self):
        return self.repo.lister()

    def creer_tache(self, id_chambre, type_tache, description, id_utilisateur):
        exiger("gerer_entretien")
        if id_chambre is None:
            raise ValueError("Choisissez une chambre.")
        if type_tache not in TYPES:
            raise ValueError("Choisissez le type de tâche.")

        statut_chambre = self.repo.statut_chambre(id_chambre)
        if statut_chambre is None:
            raise ValueError("Chambre introuvable.")
        if statut_chambre == "occupee":
            raise ValueError("Cette chambre est occupée : impossible de créer une tâche pour le moment.")

        self.repo.creer(id_chambre, type_tache, description.strip() or None, id_utilisateur)

    def demarrer(self, id_entretien):
        exiger("gerer_entretien")
        tache = self._tache(id_entretien)
        if tache[1] != "a_faire":
            raise ValueError("Seule une tâche « à faire » peut être démarrée.")
        self.repo.demarrer(id_entretien)

    def terminer(self, id_entretien, id_utilisateur):
        exiger("gerer_entretien")
        tache = self._tache(id_entretien)
        id_chambre, statut, _ = tache
        if statut == "termine":
            raise ValueError("Cette tâche est déjà terminée.")
        maintenant = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.repo.terminer(id_entretien, id_chambre, maintenant, id_utilisateur)

    def _tache(self, id_entretien):
        if id_entretien is None:
            raise ValueError("Sélectionnez une tâche.")
        tache = self.repo.trouver(id_entretien)
        if tache is None:
            raise ValueError("Tâche introuvable.")
        return tache