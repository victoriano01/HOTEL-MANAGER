from app.permissions import exiger
from database.connexion import CHEMIN_BD
from reports.facture_pdf import creer_pdf
from repositories.consommation_repository import ConsommationRepository
from repositories.facture_repository import FactureRepository
from repositories.paiement_repository import PaiementRepository

DOSSIER_FACTURES = CHEMIN_BD.parent / "factures"


class FactureService:
    def __init__(self):
        self.repo = FactureRepository()
        self.consommations = ConsommationRepository()
        self.paiements = PaiementRepository()

    def generer_pdf(self, id_reservation):
        exiger("imprimer_facture")
        if id_reservation is None:
            raise ValueError("Sélectionnez une réservation.")

        facture = self.repo.trouver_par_reservation(id_reservation)
        if facture is None:
            raise ValueError("Aucune facture pour cette réservation : le check-out n'a pas encore été fait.")

        DOSSIER_FACTURES.mkdir(exist_ok=True)
        chemin = DOSSIER_FACTURES / f"{facture['numero']}.pdf"

        creer_pdf(
            chemin, facture,
            self.consommations.lister(id_reservation),
            self.paiements.lister(id_reservation),
        )
        return chemin