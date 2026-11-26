from database.connexion import get_connexion

class   ClientRepository:
    def ajouter(self,nom,prenom,telephone,email,adresse):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "INSERT INTO client (nom, prenom, telephone, email, adresse) VALUES (?, ?, ?, ?, ?)",
            (nom, prenom, telephone, email, adresse)
        )

        connexion.commit()
        id_client = curseur.lastrowid
        connexion.close()
        return id_client
    
    def lister(self):
        connexion =get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_client, nom, prenom, telephone, email, adresse "
            "FROM client ORDER BY nom, prenom"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes
