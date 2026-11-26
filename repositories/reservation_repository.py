from database.connexion import get_connexion

class ReservationRepository:
    def lister(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT reservation.id_reservation, reservation.code, "
            "client.nom || ' ' || client.prenom, chambre.numero, "
            "reservation.date_arrivee, reservation.date_depart, "
            "reservation.nb_adultes + reservation.nb_enfants, "
            "reservation.tarif_nuit, reservation.statut "
            "FROM reservation "
            "JOIN client ON reservation.id_client = client.id_client "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "ORDER BY reservation.date_arrivee DESC"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes
    def trouver_chambre(self,id_chambre):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT chambre.statut, chambre.actif, categorie_chambre.capacite, categorie_chambre.tarif_base "
            "FROM chambre "
            "JOIN categorie_chambre ON chambre.id_categorie = categorie_chambre.id_categorie "
            "WHERE chambre.id_chambre = ?",
            (id_chambre,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat
    
    def creer_si_disponible(self, id_client, id_chambre, date_arrivee, date_depart,
                            nb_adultes, nb_enfants, tarif_nuit, statut, notes, cree_par):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute("BEGIN IMMEDIATE")

            curseur.execute(
                "SELECT COUNT(*) FROM reservation "
                "WHERE id_chambre = ? AND statut IN ('confirmee', 'en_cours') "
                "AND date_arrivee < ? AND date_depart > ?",
                (id_chambre, date_depart, date_arrivee)
            )
            if curseur.fetchone()[0] > 0:
                connexion.rollback()
                return None

            curseur.execute("SELECT COALESCE(MAX(id_reservation), 0) + 1 FROM reservation")
            numero = curseur.fetchone()[0]
            code = f"RES-{numero:04d}"

            curseur.execute(
                "INSERT INTO reservation (code, id_client, id_chambre, date_arrivee, date_depart, "
                "nb_adultes, nb_enfants, tarif_nuit, statut, notes, cree_par) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (code, id_client, id_chambre, date_arrivee, date_depart,
                 nb_adultes, nb_enfants, tarif_nuit, statut, notes, cree_par)
            )
            connexion.commit()
            return code
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

            
    def trouver(self, id_reservation):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT reservation.statut, reservation.date_arrivee, reservation.id_chambre, "
            "chambre.statut, reservation.code "
            "FROM reservation "
            "JOIN chambre ON reservation.id_chambre = chambre.id_chambre "
            "WHERE reservation.id_reservation = ?",
            (id_reservation,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def enregistrer_checkin(self, id_reservation, id_chambre, date_heure, id_utilisateur, code):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "UPDATE reservation SET statut = 'en_cours', checkin_reel = ? WHERE id_reservation = ?",
                (date_heure, id_reservation)
            )
            curseur.execute(
                "UPDATE chambre SET statut = 'occupee' WHERE id_chambre = ?",
                (id_chambre,)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'check-in', 'reservation', ?, ?)",
                (id_utilisateur, id_reservation, f"Check-in de la réservation {code}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def enregistrer_annulation(self, id_reservation, id_utilisateur, code):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "UPDATE reservation SET statut = 'annulee' WHERE id_reservation = ?",
                (id_reservation,)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'annulation', 'reservation', ?, ?)",
                (id_utilisateur, id_reservation, f"Annulation de la réservation {code}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def enregistrer_checkout(self, id_reservation, id_chambre, date_heure, id_utilisateur, code,
                             total_hebergement, total_services, total):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            annee = date_heure[:4]
            curseur.execute(
                "SELECT COUNT(*) + 1 FROM facture WHERE numero LIKE ?",
                (f"FAC-{annee}-%",)
            )
            numero = f"FAC-{annee}-{curseur.fetchone()[0]:04d}"

            curseur.execute(
                "INSERT INTO facture (numero, id_reservation, date_emission, "
                "total_hebergement, total_services, taxes, total) "
                "VALUES (?, ?, ?, ?, ?, 0, ?)",
                (numero, id_reservation, date_heure[:10],
                 total_hebergement, total_services, total)
            )
            curseur.execute(
                "UPDATE reservation SET statut = 'terminee', checkout_reel = ? WHERE id_reservation = ?",
                (date_heure, id_reservation)
            )
            curseur.execute(
                "UPDATE chambre SET statut = 'nettoyage' WHERE id_chambre = ?",
                (id_chambre,)
            )
            curseur.execute(
                "INSERT INTO entretien (id_chambre, type_tache, description) VALUES (?, 'nettoyage', ?)",
                (id_chambre, f"Nettoyage après le départ ({code})")
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'check-out', 'reservation', ?, ?)",
                (id_utilisateur, id_reservation, f"Check-out de {code}, facture {numero}")
            )
            connexion.commit()
            return numero
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()