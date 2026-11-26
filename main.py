from database.init_db import initialiser_base
from views.fenetre_connexion import FenetreConnexion
from views.fenetre_principale import FenetrePrincipale


def main():
    initialiser_base()

    while True:
        connexion = FenetreConnexion()
        connexion.mainloop()

        if not connexion.connecte:
            break

        application = FenetrePrincipale()
        application.mainloop()

        if not application.deconnexion:
            break


if __name__ == "__main__":
    main()