from database.connexion import get_connexion


class StatistiquesRepository:

    def chambres_par_statut(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute("SELECT statut, COUNT(*) FROM chambre WHERE actif = 1 GROUP BY statut")
        resultat = dict(curseur.fetchall())
        connexion.close()
        return resultat

    def arrivees_du_jour(self, jour):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT reservation.code, client.nom || ' ' || client.prenom, chambre.numero, reservation.statut "
            "FROM reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "WHERE reservation.date_arrivee = ? AND reservation.statut IN ('en_attente', 'confirmee') "
            "ORDER BY chambre.numero",
            (jour,)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def departs_du_jour(self, jour):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT reservation.code, client.nom || ' ' || client.prenom, chambre.numero, reservation.statut "
            "FROM reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "WHERE reservation.date_depart = ? AND reservation.statut = 'en_cours' "
            "ORDER BY chambre.numero",
            (jour,)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def reservations_a_venir(self, jour):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT COUNT(*) FROM reservation "
            "WHERE date_arrivee > ? AND statut IN ('en_attente', 'confirmee')",
            (jour,)
        )
        total = curseur.fetchone()[0]
        connexion.close()
        return total

    def recettes(self, debut, fin):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT COALESCE(SUM(montant), 0) FROM paiement "
            "WHERE statut = 'confirme' AND date_paiement BETWEEN ? AND ?",
            (debut, fin)
        )
        total = curseur.fetchone()[0]
        connexion.close()
        return total