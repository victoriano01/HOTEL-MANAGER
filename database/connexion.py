import os
import sqlite3
from pathlib import Path

CHEMIN_BD = Path(os.environ.get(
    "HOTEL_DB",
    Path(__file__).resolve().parent.parent / "data" / "hotel.db"
))


def get_connexion():
    connexion = sqlite3.connect(CHEMIN_BD)
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion