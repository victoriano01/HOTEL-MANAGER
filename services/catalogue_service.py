from app.permissions import exiger
from repositories.service_repository import ServiceRepository


class CatalogueService:
    def __init__(self):
        self.repo = ServiceRepository()

    def lister_services(self):
        return self.repo.lister()

    def _valider_prix(self, prix):
        try:
            prix = int(prix)
        except (ValueError, TypeError):
            raise ValueError("Le prix doit être un nombre entier.")
        if prix < 0:
            raise ValueError("Le prix ne peut pas être négatif.")
        return prix

    def ajouter_service(self, libelle, prix, id_auteur):
        exiger("gerer_services")
        libelle = libelle.strip()
        if not libelle:
            raise ValueError("Le nom du service est obligatoire.")
        prix = self._valider_prix(prix)
        if self.repo.libelle_existe(libelle):
            raise ValueError("Ce service existe déjà.")
        self.repo.ajouter(libelle, prix, id_auteur)

    def modifier_prix(self, id_service, prix, id_auteur):
        exiger("gerer_services")
        if id_service is None or self.repo.trouver(id_service) is None:
            raise ValueError("Sélectionnez un service.")
        prix = self._valider_prix(prix)
        self.repo.modifier_prix(id_service, prix, id_auteur)

    def basculer_actif(self, id_service, id_auteur):
        exiger("gerer_services")
        if id_service is None:
            raise ValueError("Sélectionnez un service.")
        service = self.repo.trouver(id_service)
        if service is None:
            raise ValueError("Service introuvable.")
        nouvel_etat = 0 if service[3] else 1
        self.repo.changer_actif(id_service, nouvel_etat, id_auteur)