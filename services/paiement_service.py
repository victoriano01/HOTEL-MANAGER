from datetime import datetime

from repositories.paiement_repository import PaiementRepository
from repositories.reservation_repository import ReservationRepository
from app.permissions import exiger

MODES = ("especes", "carte", "virement", "mobile_money")


class PaiementService:
    def __init__(self):
        self.repo = PaiementRepository()

    def situation(self, id_reservation):
        infos = self.repo.infos_reservation(id_reservation)
        if infos is None:
            raise ValueError("Réservation introuvable.")
        statut, arrivee, depart, tarif_nuit, code = infos

        d1 = datetime.strptime(arrivee, "%Y-%m-%d").date()
        d2 = datetime.strptime(depart, "%Y-%m-%d").date()
        nuits = (d2 - d1).days

        total_hebergement = nuits * tarif_nuit
        total_services = self.repo.total_consommations(id_reservation)
        total = total_hebergement + total_services
        paye = self.repo.total_paye(id_reservation)

        if paye <= 0:
            etat = "Non payé"
        elif paye < total:
            etat = "Partiel"
        else:
            etat = "Payé"

        return {
            "code": code, "statut": statut, "nuits": nuits,
            "total_hebergement": total_hebergement,
            "total_services": total_services,
            "total": total, "paye": paye, "reste": total - paye, "etat": etat,
        }

    def enregistrer_paiement(self, id_reservation, montant, mode, reference, id_utilisateur):
        exiger("gerer_paiements")
        situation = self.situation(id_reservation)

        if situation["statut"] == "annulee":
            raise ValueError("Impossible d'enregistrer un paiement sur une réservation annulée.")
        try:
            montant = int(montant)
        except ValueError:
            raise ValueError("Le montant doit être un nombre entier.")
        if montant <= 0:
            raise ValueError("Le montant doit être supérieur à 0.")
        if mode not in MODES:
            raise ValueError("Choisissez un mode de paiement.")
        if montant > situation["reste"]:
            raise ValueError(f"Le montant dépasse le reste à payer ({situation['reste']} Ar).")

        self.repo.ajouter(id_reservation, montant, mode,
                          reference.strip() or None, id_utilisateur, situation["code"])

    def lister_paiements(self, id_reservation):
        return self.repo.lister(id_reservation)
    
    def lister_situations(self):
        resultat = []
        for r in ReservationRepository().lister():
            if r[8] == "annulee":
                continue
            s = self.situation(r[0])
            resultat.append((r[0], s["code"], r[2], r[3],
                             s["total"], s["paye"], s["reste"], s["etat"]))
        return resultat