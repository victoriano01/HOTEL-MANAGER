from datetime import datetime,date

from repositories.reservation_repository import ReservationRepository
from services.paiement_service import PaiementService
from app.permissions import exiger

class ReservationService:
    def __init__(self):
        self.repo = ReservationRepository()
        self.paiement_service = PaiementService()

    def _lire_date(self, texte, nom_champ):
        try:
            return datetime.strptime(texte.strip(), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{nom_champ} invalide (format AAAA-MM-JJ).")

    def creer_reservation(self, id_client, id_chambre, date_arrivee, date_depart,
                          nb_adultes, nb_enfants, cree_par, notes=""):
        exiger("gerer_reservations")
        if id_client is None:
            raise ValueError("Choisissez un client.")
        if id_chambre is None:
            raise ValueError("Choisissez une chambre.")

        arrivee = self._lire_date(date_arrivee, "Date d'arrivée")
        depart = self._lire_date(date_depart, "Date de départ")
        if depart <= arrivee:
            raise ValueError("La date de départ doit être postérieure à la date d'arrivée.")

        try:
            nb_adultes = int(nb_adultes)
            nb_enfants = int(nb_enfants)
        except ValueError:
            raise ValueError("Le nombre de personnes doit être un nombre entier.")
        if nb_adultes < 1:
            raise ValueError("Il faut au moins un adulte.")
        if nb_enfants < 0:
            raise ValueError("Le nombre d'enfants ne peut pas être négatif.")

        chambre = self.repo.trouver_chambre(id_chambre)
        if chambre is None:
            raise ValueError("Chambre introuvable.")
        statut_chambre, actif, capacite, tarif_base = chambre

        if not actif or statut_chambre == "maintenance":
            raise ValueError("Cette chambre n'est pas attribuable (désactivée ou en maintenance).")
        if nb_adultes + nb_enfants > capacite:
            raise ValueError(f"La capacité de la chambre est de {capacite} personne(s).")

        code = self.repo.creer_si_disponible(
            id_client, id_chambre, arrivee.isoformat(), depart.isoformat(),
            nb_adultes, nb_enfants, tarif_base, "confirmee", notes, cree_par
        )
        if code is None:
            raise ValueError("Cette chambre est déjà réservée sur cette période.")
        return code
    def lister_reservations(self):
        return self.repo.lister()
    

    def faire_checkin(self, id_reservation, id_utilisateur):
        exiger("gerer_reservations")
        if id_reservation is None:
            raise ValueError("Sélectionnez une réservation.")

        reservation = self.repo.trouver(id_reservation)
        if reservation is None:
            raise ValueError("Réservation introuvable.")
        statut, date_arrivee, id_chambre, statut_chambre, code = reservation

        if statut != "confirmee":
            raise ValueError("Seule une réservation confirmée peut faire l'objet d'un check-in.")
        if date_arrivee > date.today().isoformat():
            raise ValueError(f"L'arrivée est prévue le {date_arrivee} : check-in impossible avant cette date.")
        if statut_chambre != "disponible":
            raise ValueError(f"La chambre n'est pas disponible (état : {statut_chambre}).")

        maintenant = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.repo.enregistrer_checkin(id_reservation, id_chambre, maintenant, id_utilisateur, code)

    def annuler(self, id_reservation, id_utilisateur):
        exiger("gerer_reservations")
        if id_reservation is None:
            raise ValueError("Sélectionnez une réservation.")

        reservation = self.repo.trouver(id_reservation)
        if reservation is None:
            raise ValueError("Réservation introuvable.")
        statut, _, _, _, code = reservation

        if statut not in ("en_attente", "confirmee"):
            raise ValueError("Seule une réservation en attente ou confirmée peut être annulée.")

        self.repo.enregistrer_annulation(id_reservation, id_utilisateur, code)


    def faire_checkout(self, id_reservation, id_utilisateur):
        exiger("gerer_reservations")
        if id_reservation is None:
            raise ValueError("Sélectionnez une réservation.")

        reservation = self.repo.trouver(id_reservation)
        if reservation is None:
            raise ValueError("Réservation introuvable.")
        statut, _, id_chambre, _, code = reservation

        if statut != "en_cours":
            raise ValueError("Seul un séjour en cours peut faire l'objet d'un check-out.")

        situation = self.paiement_service.situation(id_reservation)
        if situation["reste"] > 0:
            raise ValueError(
                f"Solde impayé : il reste {situation['reste']} Ar à payer. "
                "Enregistrez le paiement avant le check-out."
            )

        maintenant = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.repo.enregistrer_checkout(
            id_reservation, id_chambre, maintenant, id_utilisateur, code,
            situation["total_hebergement"], situation["total_services"], situation["total"]
        )