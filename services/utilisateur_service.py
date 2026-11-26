import sqlite3

from app.permissions import exiger
from app.securite import hasher_mot_de_passe
from repositories.utilisateur_repository import UtilisateurRepository


class UtilisateurService:
    def __init__(self):
        self.repo = UtilisateurRepository()

    def lister_utilisateurs(self):
        return self.repo.lister()

    def lister_roles(self):
        return self.repo.lister_roles()

    def creer_utilisateur(self, nom, login, mot_de_passe, id_role, id_auteur):
        exiger("gerer_utilisateurs")
        nom = nom.strip()
        login = login.strip()

        if not nom:
            raise ValueError("Le nom est obligatoire.")
        if len(login) < 3:
            raise ValueError("L'identifiant doit contenir au moins 3 caractères.")
        if len(mot_de_passe) < 8:
            raise ValueError("Le mot de passe doit contenir au moins 8 caractères.")
        if id_role is None:
            raise ValueError("Choisissez un rôle.")

        try:
            self.repo.creer(nom, login, hasher_mot_de_passe(mot_de_passe), id_role, id_auteur)
        except sqlite3.IntegrityError:
            raise ValueError("Cet identifiant existe déjà.")

    def basculer_actif(self, id_utilisateur, id_courant):
        exiger("gerer_utilisateurs")
        if id_utilisateur is None:
            raise ValueError("Sélectionnez un utilisateur.")
        if id_utilisateur == id_courant:
            raise ValueError("Vous ne pouvez pas désactiver votre propre compte.")

        utilisateur = self.repo.trouver(id_utilisateur)
        if utilisateur is None:
            raise ValueError("Utilisateur introuvable.")
        login, actif = utilisateur

        self.repo.changer_actif(id_utilisateur, 0 if actif else 1, id_courant, login)