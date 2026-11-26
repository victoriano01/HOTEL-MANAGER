import sqlite3

from repositories.chambre_repository import ChambreRepository
from app.permissions import exiger

class ChambreService:
    def __init__(self):
        self.repo = ChambreRepository()

    def creer_chambre(self, numero, id_categorie, etage):
        exiger("gerer_chambres")
        numero = numero.strip()

        if not numero:
            raise ValueError("Le numéro de chambre est obligatoire.")
        if id_categorie is None:
            raise ValueError("Choisissez une catégorie.")
        try:
            etage = int(etage)
        except ValueError:
            raise ValueError("L'étage doit être un nombre entier.")
        if etage < 0:
            raise ValueError("L'étage ne peut pas être négatif.")

        try:
            return self.repo.ajouter(numero, id_categorie, etage)
        except sqlite3.IntegrityError:
            raise ValueError("Ce numéro de chambre existe déjà.")

    def lister_chambres(self):
        return self.repo.lister()

    def lister_categories(self):
        return self.repo.lister_categories()