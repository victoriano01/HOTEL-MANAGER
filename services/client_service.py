import re 

from repositories.client_repository import ClientRepository
from app.permissions import exiger

class   ClientService:
    def __init__(self):
        self.repo = ClientRepository()

    def creer_client(self, nom, prenom, telephone, email, adresse):
        exiger("gerer_clients")
        nom = nom.strip()
        prenom = prenom.strip()
        telephone = telephone.strip()
        email = email.strip()
        adresse = adresse.strip()

        if not nom:
            raise ValueError ("Le nom est obligatoire.")
        if not prenom:
            raise ValueError("Le prénom est obligatoire.")
        if telephone and not re.fullmatch(r"\+?[0-9 ]{6,15}", telephone):
            raise ValueError("Le téléphone n'est pas valide.")
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("L'adresse e-mail n'est pas valide.")
        
        return self.repo.ajouter(nom, prenom, telephone, email, adresse)
    
    def lister_clients(self):
        return self.repo.lister()