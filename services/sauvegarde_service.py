import sqlite3
from datetime import datetime

from app.permissions import exiger
from database.connexion import CHEMIN_BD

DOSSIER_SAUVEGARDES = CHEMIN_BD.parent / "sauvegardes"


class SauvegardeService:

    def sauvegarder(self):
        exiger("sauvegarder")
        DOSSIER_SAUVEGARDES.mkdir(exist_ok=True)

        nom = f"hotel_{datetime.now():%Y%m%d_%H%M%S}.db"
        destination = DOSSIER_SAUVEGARDES / nom

        source = sqlite3.connect(CHEMIN_BD)
        copie = sqlite3.connect(destination)
        try:
            source.backup(copie)
        finally:
            copie.close()
            source.close()

        return destination