from datetime import date

from database.connexion import get_connexion


class PaiementRepository:

    def infos_reservation(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT statut, date_arrivee, date_depart, tarif_nuit, code "
            "FROM reservation WHERE id_reservation = ?",
            (id_reservation,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def total_consommations(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT COALESCE(SUM(quantite * prix_unitaire), 0) "
            "FROM consommation WHERE id_reservation = ?",
            (id_reservation,)
        )
        total = curseur.fetchone()[0]
        connexion.close()
        return total

    def total_paye(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT COALESCE(SUM(montant), 0) "
            "FROM paiement WHERE id_reservation = ? AND statut = 'confirme'",
            (id_reservation,)
        )
        total = curseur.fetchone()[0]
        connexion.close()
        return total

    def lister(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_paiement, date_paiement, montant, mode, reference, statut "
            "FROM paiement WHERE id_reservation = ? ORDER BY id_paiement",
            (id_reservation,)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def ajouter(self, id_reservation, montant, mode, reference, id_utilisateur, code):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "INSERT INTO paiement (id_reservation, date_paiement, montant, mode, reference, saisi_par) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (id_reservation, date.today().isoformat(), montant, mode, reference, id_utilisateur)
            )
            id_paiement = curseur.lastrowid
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'paiement', 'paiement', ?, ?)",
                (id_utilisateur, id_paiement, f"Paiement de {montant} Ar ({mode}) sur {code}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()