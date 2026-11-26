from database.connexion import get_connexion


class RapportRepository:

    def paiements(self, debut, fin):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT SUBSTR(paiement.date_paiement, 1, 10), reservation.code, "
            "client.nom || ' ' || client.prenom, paiement.mode, paiement.montant "
            "FROM paiement "
            "JOIN reservation ON paiement.id_reservation = reservation.id_reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "WHERE paiement.statut = 'confirme' "
            "AND SUBSTR(paiement.date_paiement, 1, 10) BETWEEN ? AND ? "
            "ORDER BY paiement.date_paiement",
            (debut, fin)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def reservations(self, debut, fin):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT reservation.code, client.nom || ' ' || client.prenom, chambre.numero, "
            "reservation.date_arrivee, reservation.date_depart, reservation.statut, "
            "reservation.tarif_nuit "
            "FROM reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "WHERE reservation.date_arrivee BETWEEN ? AND ? "
            "ORDER BY reservation.date_arrivee",
            (debut, fin)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes