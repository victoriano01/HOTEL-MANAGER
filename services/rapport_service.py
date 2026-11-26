import csv
from datetime import datetime, date

from app.permissions import exiger
from database.connexion import CHEMIN_BD
from repositories.rapport_repository import RapportRepository

TYPES = ("Paiements", "Réservations")

COLONNES = {
    "Paiements": ("Date", "Réservation", "Client", "Mode", "Montant (Ar)"),
    "Réservations": ("Code", "Client", "Chambre", "Arrivée", "Départ", "Statut", "Tarif/nuit (Ar)"),
}


class RapportService:
    def __init__(self):
        self.repo = RapportRepository()

    def _verifier_dates(self, debut, fin):
        try:
            d = datetime.strptime(debut.strip(), "%Y-%m-%d")
            f = datetime.strptime(fin.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("Les dates doivent avoir la forme AAAA-MM-JJ (ex : 2026-12-01).")
        if f < d:
            raise ValueError("La date de fin doit être après la date de début.")
        return debut.strip(), fin.strip()

    def generer(self, type_rapport, debut, fin):
        exiger("voir_rapports")
        if type_rapport not in TYPES:
            raise ValueError("Choisissez un type de rapport.")
        debut, fin = self._verifier_dates(debut, fin)

        if type_rapport == "Paiements":
            lignes = self.repo.paiements(debut, fin)
            total = sum(ligne[4] for ligne in lignes)
            resume = f"{len(lignes)} paiement(s) — total : {total:,} Ar".replace(",", " ")
        else:
            lignes = self.repo.reservations(debut, fin)
            resume = f"{len(lignes)} réservation(s)"
        return COLONNES[type_rapport], lignes, resume

    def exporter_csv(self, type_rapport, debut, fin):
        colonnes, lignes, _ = self.generer(type_rapport, debut, fin)

        dossier = CHEMIN_BD.parent / "exports"
        dossier.mkdir(parents=True, exist_ok=True)
        nom = f"rapport_{type_rapport.lower().replace('é', 'e')}_{date.today().isoformat()}.csv"
        chemin = dossier / nom

        with open(chemin, "w", newline="", encoding="utf-8-sig") as fichier:
            ecrivain = csv.writer(fichier, delimiter=";")
            ecrivain.writerow(colonnes)
            ecrivain.writerows(lignes)
        return chemin