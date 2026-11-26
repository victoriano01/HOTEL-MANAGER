import sqlite3

from app.securite import hasher_mot_de_passe

connexion = sqlite3.connect("data/hotel.db")
connexion.execute("PRAGMA foreign_keys = ON")
curseur = connexion.cursor()

# ---------- Rôles ----------
roles = [
    ("Administrateur", "Gère les comptes, paramètres et sauvegardes"),
    ("Réceptionniste", "Gère clients, réservations, arrivées et départs"),
    ("Comptable", "Gère paiements, factures et états financiers"),
    ("Responsable d'étage", "Gère nettoyage et maintenance des chambres"),
    ("Directeur", "Consulte indicateurs et rapports"),
]

for role in roles:
    curseur.execute(
        "INSERT OR IGNORE INTO role (nom, description) VALUES (?, ?)",
        role
    )

# ---------- Catégories de chambres ----------
categories = [
    ("Simple", 1, 80000, "Chambre pour une personne"),
    ("Double", 2, 120000, "Chambre pour deux personnes"),
    ("Suite", 4, 300000, "Suite familiale avec salon"),
]

for categorie in categories:
    curseur.execute(
        "INSERT OR IGNORE INTO categorie_chambre (libelle, capacite, tarif_base, description) VALUES (?, ?, ?, ?)",
        categorie
    )

# ---------- Utilisateurs ----------
utilisateurs = [
    ("Administrateur", "admin", "admin123", "Administrateur"),
    ("Réceptionniste", "reception", "reception123", "Réceptionniste"),
    ("Comptable", "comptable", "comptable123", "Comptable"),
    ("Responsable d'étage", "etage", "etage123", "Responsable d'étage"),
    ("Directeur", "directeur", "directeur123", "Directeur"),
]

for nom, login, mot_de_passe, nom_role in utilisateurs:
    curseur.execute("SELECT id_role FROM role WHERE nom = ?", (nom_role,))
    id_role = curseur.fetchone()[0]
    curseur.execute(
        "INSERT OR IGNORE INTO utilisateur (nom, login, password_hash, id_role) VALUES (?, ?, ?, ?)",
        (nom, login, hasher_mot_de_passe(mot_de_passe), id_role)
    )

# ---------- Services ----------
services = [
    ("Petit-déjeuner", 15000),
    ("Blanchisserie", 10000),
    ("Restauration", 25000),
    ("Transport", 30000),
]

for service in services:
    curseur.execute(
        "INSERT OR IGNORE INTO service_hotel (libelle, prix) VALUES (?, ?)",
        service
    )

connexion.commit()

curseur.execute("SELECT id_utilisateur, nom, login, id_role FROM utilisateur")
print(curseur.fetchall())

connexion.close()