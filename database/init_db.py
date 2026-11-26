from database.connexion import CHEMIN_BD, get_connexion

SCHEMA = """
CREATE TABLE IF NOT EXISTS categorie_chambre (
    id_categorie INTEGER PRIMARY KEY AUTOINCREMENT,
    libelle      TEXT    NOT NULL UNIQUE,
    capacite     INTEGER NOT NULL CHECK (capacite > 0),
    tarif_base   INTEGER NOT NULL CHECK (tarif_base >= 0),
    description  TEXT
);

CREATE TABLE IF NOT EXISTS chambre (
    id_chambre   INTEGER PRIMARY KEY AUTOINCREMENT,
    numero       TEXT    NOT NULL UNIQUE,
    id_categorie INTEGER NOT NULL,
    etage        INTEGER NOT NULL,
    statut       TEXT    NOT NULL DEFAULT 'disponible'
                 CHECK (statut IN ('disponible', 'occupee', 'nettoyage', 'maintenance')),
    actif        INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (id_categorie) REFERENCES categorie_chambre (id_categorie)
);

CREATE TABLE IF NOT EXISTS role (
    id_role     INTEGER PRIMARY KEY AUTOINCREMENT,
    nom         TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS utilisateur (
    id_utilisateur INTEGER PRIMARY KEY AUTOINCREMENT,
    nom            TEXT    NOT NULL,
    login          TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    id_role        INTEGER NOT NULL,
    actif          INTEGER NOT NULL DEFAULT 1,
    date_creation  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_role) REFERENCES role (id_role)
);

CREATE TABLE IF NOT EXISTS journal_action (
    id_action      INTEGER PRIMARY KEY AUTOINCREMENT,
    id_utilisateur INTEGER NOT NULL,
    date_action    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    action         TEXT    NOT NULL,
    table_cible    TEXT,
    id_cible       INTEGER,
    details        TEXT,
    FOREIGN KEY (id_utilisateur) REFERENCES utilisateur (id_utilisateur)
);

CREATE TABLE IF NOT EXISTS client (
    id_client       INTEGER PRIMARY KEY AUTOINCREMENT,
    nom             TEXT NOT NULL,
    prenom          TEXT NOT NULL,
    telephone       TEXT,
    email           TEXT,
    adresse         TEXT,
    piece_reference TEXT,
    date_creation   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reservation (
    id_reservation   INTEGER PRIMARY KEY AUTOINCREMENT,
    code             TEXT    NOT NULL UNIQUE,
    id_client        INTEGER NOT NULL,
    id_chambre       INTEGER NOT NULL,
    date_reservation TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    date_arrivee     TEXT    NOT NULL,
    date_depart      TEXT    NOT NULL,
    nb_adultes       INTEGER NOT NULL CHECK (nb_adultes >= 1),
    nb_enfants       INTEGER NOT NULL DEFAULT 0 CHECK (nb_enfants >= 0),
    tarif_nuit       INTEGER NOT NULL CHECK (tarif_nuit >= 0),
    statut           TEXT    NOT NULL DEFAULT 'en_attente'
                     CHECK (statut IN ('en_attente', 'confirmee', 'en_cours', 'terminee', 'annulee')),
    notes            TEXT,
    cree_par         INTEGER NOT NULL,
    checkin_reel     TEXT,
    checkout_reel    TEXT,
    CHECK (date_depart > date_arrivee),
    FOREIGN KEY (id_client)  REFERENCES client (id_client),
    FOREIGN KEY (id_chambre) REFERENCES chambre (id_chambre),
    FOREIGN KEY (cree_par)   REFERENCES utilisateur (id_utilisateur)
);

CREATE TABLE IF NOT EXISTS paiement (
    id_paiement    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_reservation INTEGER NOT NULL,
    date_paiement  TEXT    NOT NULL,
    montant        INTEGER NOT NULL CHECK (montant > 0),
    mode           TEXT    NOT NULL CHECK (mode IN ('especes', 'carte', 'virement', 'mobile_money')),
    reference      TEXT,
    statut         TEXT    NOT NULL DEFAULT 'confirme'
                   CHECK (statut IN ('confirme', 'annule', 'rembourse')),
    saisi_par      INTEGER NOT NULL,
    FOREIGN KEY (id_reservation) REFERENCES reservation (id_reservation),
    FOREIGN KEY (saisi_par)      REFERENCES utilisateur (id_utilisateur)
);

CREATE TABLE IF NOT EXISTS service_hotel (
    id_service INTEGER PRIMARY KEY AUTOINCREMENT,
    libelle    TEXT    NOT NULL UNIQUE,
    prix       INTEGER NOT NULL CHECK (prix >= 0),
    actif      INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS consommation (
    id_consommation   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_reservation    INTEGER NOT NULL,
    id_service        INTEGER NOT NULL,
    date_consommation TEXT    NOT NULL,
    quantite          INTEGER NOT NULL CHECK (quantite > 0),
    prix_unitaire     INTEGER NOT NULL CHECK (prix_unitaire >= 0),
    ajoute_par        INTEGER NOT NULL,
    FOREIGN KEY (id_reservation) REFERENCES reservation (id_reservation),
    FOREIGN KEY (id_service)     REFERENCES service_hotel (id_service),
    FOREIGN KEY (ajoute_par)     REFERENCES utilisateur (id_utilisateur)
);

CREATE TABLE IF NOT EXISTS facture (
    id_facture        INTEGER PRIMARY KEY AUTOINCREMENT,
    numero            TEXT    NOT NULL UNIQUE,
    id_reservation    INTEGER NOT NULL UNIQUE,
    date_emission     TEXT    NOT NULL,
    total_hebergement INTEGER NOT NULL,
    total_services    INTEGER NOT NULL,
    taxes             INTEGER NOT NULL DEFAULT 0,
    total             INTEGER NOT NULL,
    statut            TEXT    NOT NULL DEFAULT 'emise' CHECK (statut IN ('emise', 'annulee')),
    FOREIGN KEY (id_reservation) REFERENCES reservation (id_reservation)
);

CREATE TABLE IF NOT EXISTS entretien (
    id_entretien  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_chambre    INTEGER NOT NULL,
    type_tache    TEXT    NOT NULL CHECK (type_tache IN ('nettoyage', 'maintenance')),
    description   TEXT,
    date_creation TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    date_fin      TEXT,
    statut        TEXT    NOT NULL DEFAULT 'a_faire' CHECK (statut IN ('a_faire', 'en_cours', 'termine')),
    assigne_a     INTEGER,
    FOREIGN KEY (id_chambre) REFERENCES chambre (id_chambre),
    FOREIGN KEY (assigne_a)  REFERENCES utilisateur (id_utilisateur)
);

CREATE INDEX IF NOT EXISTS idx_reservation_chambre_dates ON reservation (id_chambre, date_arrivee, date_depart);
CREATE INDEX IF NOT EXISTS idx_reservation_client ON reservation (id_client);
CREATE INDEX IF NOT EXISTS idx_reservation_statut ON reservation (statut);
CREATE INDEX IF NOT EXISTS idx_paiement_reservation ON paiement (id_reservation);
CREATE INDEX IF NOT EXISTS idx_consommation_reservation ON consommation (id_reservation);
CREATE INDEX IF NOT EXISTS idx_chambre_categorie ON chambre (id_categorie);
CREATE INDEX IF NOT EXISTS idx_entretien_chambre ON entretien (id_chambre);
"""


def initialiser_base():
    CHEMIN_BD.parent.mkdir(parents=True, exist_ok=True)
    connexion = get_connexion()
    try:
        connexion.executescript(SCHEMA)
        connexion.commit()
    finally:
        connexion.close()


if __name__ == "__main__":
    initialiser_base()
    print("Toutes les tables ont été créées avec succès")