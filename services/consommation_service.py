from repositories.consommation_repository import ConsommationRepository
from app.permissions import exiger

class ConsommationService:
    def __init__(self):
        self.repo = ConsommationRepository()

    def ajouter_consommation(self, id_reservation, id_service, quantite, id_utilisateur):
        exiger("gerer_consommations")
        infos = self.repo.infos_reservation(id_reservation)
        if infos is None:
            raise ValueError("Réservation introuvable.")
        statut, _ = infos
        if statut != "en_cours":
            raise ValueError("On ne peut ajouter des consommations qu'à un séjour en cours (après le check-in).")

        if id_service is None:
            raise ValueError("Choisissez un service.")
        service = self.repo.trouver_service(id_service)
        if service is None or not service[1]:
            raise ValueError("Ce service n'est pas disponible.")
        prix_unitaire = service[0]

        try:
            quantite = int(quantite)
        except ValueError:
            raise ValueError("La quantité doit être un nombre entier.")
        if quantite <= 0:
            raise ValueError("La quantité doit être supérieure à 0.")

        self.repo.ajouter(id_reservation, id_service, quantite, prix_unitaire, id_utilisateur)

    def lister_consommations(self, id_reservation):
        return self.repo.lister(id_reservation)

    def lister_services(self):
        return self.repo.lister_services_actifs()