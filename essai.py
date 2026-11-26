from database.connexion import get_connexion
from services.reservation_service import ReservationService

connexion = get_connexion()
connexion.execute("DELETE FROM reservation")
connexion.commit()
connexion.close()

service = ReservationService()


def essai(titre, **donnees):
    try:
        code = service.creer_reservation(**donnees)
        print(f"{titre} : OK ({code})")
    except ValueError as erreur:
        print(f"{titre} : REFUSÉ ({erreur})")


base = dict(id_client=1, cree_par=1, nb_enfants=0)

essai("1. Réservation valide", id_chambre=2, date_arrivee="2026-12-01", date_depart="2026-12-05", nb_adultes=2, **base)
essai("2. Chevauchement", id_chambre=2, date_arrivee="2026-12-03", date_depart="2026-12-07", nb_adultes=1, **base)
essai("3. Départ = arrivée suivante", id_chambre=2, date_arrivee="2026-12-05", date_depart="2026-12-08", nb_adultes=1, **base)
essai("4. Trop de personnes", id_chambre=1, date_arrivee="2026-12-01", date_depart="2026-12-03", nb_adultes=2, **base)
essai("5. Départ avant arrivée", id_chambre=1, date_arrivee="2026-12-10", date_depart="2026-12-08", nb_adultes=1, **base)
essai("6. Mauvais format de date", id_chambre=1, date_arrivee="05/12/2026", date_depart="2026-12-08", nb_adultes=1, **base)