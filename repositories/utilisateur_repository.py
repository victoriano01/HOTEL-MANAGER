from database.connexion import get_connexion


class UtilisateurRepository:

    def trouver_par_login(self, login):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT utilisateur.id_utilisateur, utilisateur.nom, utilisateur.password_hash, "
            "utilisateur.actif, role.nom "
            "FROM utilisateur "
            "JOIN role ON utilisateur.id_role = role.id_role "
            "WHERE utilisateur.login = ?",
            (login,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def journaliser(self, id_utilisateur, action, details):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
            "VALUES (?, ?, 'utilisateur', ?, ?)",
            (id_utilisateur, action, id_utilisateur, details)
        )
        connexion.commit()
        connexion.close()

    def lister(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT utilisateur.id_utilisateur, utilisateur.nom, utilisateur.login, "
            "role.nom, utilisateur.actif "
            "FROM utilisateur "
            "JOIN role ON utilisateur.id_role = role.id_role "
            "ORDER BY utilisateur.id_utilisateur"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def lister_roles(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute("SELECT id_role, nom FROM role ORDER BY id_role")
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def creer(self, nom, login, password_hash, id_role, id_auteur):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "INSERT INTO utilisateur (nom, login, password_hash, id_role) VALUES (?, ?, ?, ?)",
                (nom, login, password_hash, id_role)
            )
            id_utilisateur = curseur.lastrowid
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, 'creation compte', 'utilisateur', ?, ?)",
                (id_auteur, id_utilisateur, f"Compte {login} créé")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()

    def trouver(self, id_utilisateur):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT login, actif FROM utilisateur WHERE id_utilisateur = ?",
            (id_utilisateur,)
        )
        resultat = curseur.fetchone()
        connexion.close()
        return resultat

    def changer_actif(self, id_utilisateur, actif, id_auteur, login):
        connexion = get_connexion()
        curseur = connexion.cursor()
        try:
            curseur.execute(
                "UPDATE utilisateur SET actif = ? WHERE id_utilisateur = ?",
                (actif, id_utilisateur)
            )
            action = "activation compte" if actif else "desactivation compte"
            curseur.execute(
                "INSERT INTO journal_action (id_utilisateur, action, table_cible, id_cible, details) "
                "VALUES (?, ?, 'utilisateur', ?, ?)",
                (id_auteur, action, id_utilisateur, f"Compte {login} : {action}")
            )
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            connexion.close()