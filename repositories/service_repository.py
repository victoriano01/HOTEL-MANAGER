from database.connexion import get_connexion


class ServiceRepository:

    def lister(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_service, libelle, prix, actif FROM service_hotel ORDER BY libelle"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def trouver(self, id_service):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_service, libelle, prix, actif FROM service_hotel WHERE id_service = ?",
            (id_service,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def libelle_existe(self, libelle):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT 1 FROM service_hotel WHERE LOWER(libelle) = LOWER(?)", (libelle,)
        )
        resultat = curseur.fetchone() is not None
        connexion.close()
        return resultat

    def ajouter(self, libelle, prix, id_auteur):
        connexion = get_connexion()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "INSERT INTO service_hotel (libelle, prix) VALUES (?, ?)", (libelle, prix)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'ajout_service', 'service_hotel', ?, ?)",
                (id_auteur, curseur.lastrowid, f"{libelle} à {prix}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def modifier_prix(self, id_service, prix, id_auteur):
        connexion = get_connexion()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "UPDATE service_hotel SET prix = ? WHERE id_service = ?", (prix, id_service)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'modif_prix_service', 'service_hotel', ?, ?)",
                (id_auteur, id_service, f"nouveau prix {prix}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def changer_actif(self, id_service, actif, id_auteur):
        connexion = get_connexion()
        try:
            curseur = connexion.cursor()
            curseur.execute(
                "UPDATE service_hotel SET actif = ? WHERE id_service = ?", (actif, id_service)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'activation_service', 'service_hotel', ?, ?)",
                (id_auteur, id_service, "activé" if actif else "désactivé")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()