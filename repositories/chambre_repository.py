from database.connexion import get_connexion


class ChambreRepository:

    def lister(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT chambre.id_chambre, chambre.numero, categorie_chambre.libelle, "
            "chambre.etage, categorie_chambre.tarif_base, chambre.statut "
            "FROM chambre "
            "JOIN categorie_chambre ON chambre.id_categorie = categorie_chambre.id_categorie "
            "ORDER BY chambre.numero"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes

    def lister_categories(self):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id_categorie, libelle, capacite, tarif_base "
            "FROM categorie_chambre ORDER BY tarif_base"
        )
        lignes = curseur.fetchall()
        connexion.close()
        return lignes
    
    def ajouter(self,numero, id_categorie, etage):
        connexion = get_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            "INSERT INTO chambre (numero,id_categorie,etage) VALUES (?,?,?)",
            (numero,id_categorie,etage)
        )
        connexion.commit()
        id_chambre = curseur.lastrowid
        connexion.close()
        return id_chambre
        