from database.connexion import get_connexion


class EntretienRepository:

    def lister(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT entretien.id_entretien, chambre.numero, entretien.type_tache, "
            "entretien.description, entretien.date_creation, entretien.date_fin, entretien.statut "
            "FROM entretien "
            "JOIN chambre ON entretien.id_chambre = chambre.id_chambre "
            "ORDER BY (entretien.statut = 'termine'), entretien.id_entretien DESC"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def trouver(self, id_entretien):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_chambre, statut, type_tache FROM entretien WHERE id_entretien = ?",
            (id_entretien,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def statut_chambre(self, id_chambre):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute("SELECT statut FROM chambre WHERE id_chambre = ?", (id_chambre,))
        resultat = curseur.fetchone()
        connexion.close()
        return resultat[0] if resultat else None

    def creer(self, id_chambre, type_tache, description, id_utilisateur):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "INSERT INTO entretien (id_chambre, type_tache, description) VALUES (?, ?, ?)",
                (id_chambre, type_tache, description)
            )
            id_entretien = curseur.lastrowid
            curseur.execute(
                "UPDATE chambre SET statut = ? WHERE id_chambre = ?",
                (type_tache, id_chambre)
            )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'creation tache', 'entretien', ?, ?)",
                (id_utilisateur, id_entretien, f"Tâche de {type_tache} créée")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def demarrer(self, id_entretien):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "UPDATE entretien SET statut = 'en_cours' WHERE id_entretien = ?",
            (id_entretien,)
        )
        connexion.commit()
        connexion.close()

    def terminer(self, id_entretien, id_chambre, date_fin, id_utilisateur):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "UPDATE entretien SET statut = 'termine', date_fin = ? WHERE id_entretien = ?",
                (date_fin, id_entretien)
            )
            curseur.execute(
                "SELECT COUNT(*) FROM entretien WHERE id_chambre = ? AND statut != 'termine'",
                (id_chambre,)
            )
            if curseur.fetchone()[0] == 0:
                curseur.execute(
                    "UPDATE chambre SET statut = 'disponible' "
                    "WHERE id_chambre = ? AND statut IN ('nettoyage', 'maintenance')",
                    (id_chambre,)
                )
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'fin tache', 'entretien', ?, 'Tâche terminée')",
                (id_utilisateur, id_entretien)
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()