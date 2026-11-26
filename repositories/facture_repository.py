from database.connexion import get_connexion


class FactureRepository:

    def trouver_par_reservation(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT facture.numero, facture.date_emission, facture.total_hebergement, "
            "facture.total_services, facture.taxes, facture.total, facture.statut, "
            "reservation.code, reservation.date_arrivee, reservation.date_depart, "
            "reservation.tarif_nuit, client.nom, client.prenom, client.telephone, chambre.numero "
            "FROM facture "
            "JOIN reservation ON facture.id_reservation = reservation.id_reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "WHERE facture.id_reservation = ?",
            (id_reservation,)
        )
        ligne = curseur.fetchone()
        connexion.close()
        if ligne is None:
            return None

        cles = ["numero", "date_emission", "total_hebergement", "total_services", "taxes",
                "total", "statut", "code", "date_arrivee", "date_depart", "tarif_nuit",
                "nom", "prenom", "telephone", "chambre"]
        return dict(zip(cles, ligne))