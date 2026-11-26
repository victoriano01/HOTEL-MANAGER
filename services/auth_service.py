from app.securite import verifier_mot_de_passe
from repositories.utilisateur_repository import UtilisateurRepository


class AuthService:
    def __init__(self):
        self.repo = UtilisateurRepository()

    def authentifier(self, login, mot_de_passe):
        login = login.strip()
        if not login or not mot_de_passe:
            raise ValueError("Saisissez votre identifiant et votre mot de passe.")

        utilisateur = self.repo.trouver_par_login(login)
        if utilisateur is None or not verifier_mot_de_passe(mot_de_passe, utilisateur[2]):
            raise ValueError("Identifiant ou mot de passe incorrect.")

        id_utilisateur, nom, _, actif, role = utilisateur
        if not actif:
            raise ValueError("Ce compte est désactivé.")

        self.repo.journaliser(id_utilisateur, "connexion", f"Connexion de {login}")
        return {"id": id_utilisateur, "nom": nom, "role": role}