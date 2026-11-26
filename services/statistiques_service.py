from datetime import date

from app.permissions import a_le_droit
from repositories.statistiques_repository import StatistiquesRepository


class StatistiquesService:
    def __init__(self):
        self.repo = StatistiquesRepository()

    def tableau_de_bord(self):
        aujourdhui = date.today()
        jour = aujourdhui.isoformat()
        debut_mois = aujourdhui.replace(day=1).isoformat()

        par_statut = self.repo.chambres_par_statut()
        disponibles = par_statut.get("disponible", 0)
        occupees = par_statut.get("occupee", 0)
        nettoyage = par_statut.get("nettoyage", 0)
        maintenance = par_statut.get("maintenance", 0)
        total_chambres = disponibles + occupees + nettoyage + maintenance
        taux = round(occupees * 100 / total_chambres) if total_chambres else 0

        recettes = None
        if a_le_droit("voir_recettes"):
            recettes = self.repo.recettes(debut_mois, jour)

        return {
            "disponibles": disponibles,
            "occupees": occupees,
            "nettoyage": nettoyage,
            "maintenance": maintenance,
            "taux_occupation": taux,
            "arrivees": self.repo.arrivees_du_jour(jour),
            "departs": self.repo.departs_du_jour(jour),
            "a_venir": self.repo.reservations_a_venir(jour),
            "recettes_mois": recettes,
        }