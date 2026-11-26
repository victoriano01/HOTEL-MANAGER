from datetime import date

from database.connexion import get_connexion


class ConsommationRepository:

    def infos_reservation(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT statut, code FROM reservation WHERE id_reservation = ?",
            (id_reservation,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def lister_services_actifs(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_service, libelle, prix FROM service_hotel "
            "WHERE actif = 1 ORDER BY libelle"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def trouver_service(self, id_service):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT prix, actif FROM service_hotel WHERE id_service = ?",
            (id_service,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def lister(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT consommation.id_consommation, consommation.date_consommation, "
            "service_hotel.libelle, consommation.quantite, consommation.prix_unitaire, "
            "consommation.quantite * consommation.prix_unitaire "
            "FROM consommation "
            "JOIN service_hotel ON consommation.id_service = service_hotel.id_service "
            "WHERE consommation.id_reservation = ? "
            "ORDER BY consommation.id_consommation",
            (id_reservation,)
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def ajouter(self, id_reservation, id_service, quantite, prix_unitaire, id_utilisateur):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "INSERT INTO consommation (id_reservation, id_service, date_consommation, "
            "quantite, prix_unitaire, ajoute_par) VALUES (?, ?, ?, ?, ?, ?)",
            (id_reservation, id_service, date.today().isoformat(),
             quantite, prix_unitaire, id_utilisateur)
        )
        connexion.commit()
        connexion.close()