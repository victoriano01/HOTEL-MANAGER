import os
import tempfile
import unittest

# La base de test est un fichier temporaire : on ne touche jamais à data/hotel.db.
# Cette ligne doit être exécutée AVANT d'importer le module database.
os.environ["HOTEL_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

import sqlite3
from datetime import date, timedelta

from app import session
from app.securite import hasher_mot_de_passe, verifier_mot_de_passe
from database.connexion import CHEMIN_BD, get_connexion
from database.init_db import initialiser_base
from services.auth_service import AuthService
from services.consommation_service import ConsommationService
from services.paiement_service import PaiementService
from services.reservation_service import ReservationService
from services.sauvegarde_service import SauvegardeService
from services.utilisateur_service import UtilisateurService


class BaseTest(unittest.TestCase):

    def setUp(self):
        if CHEMIN_BD.exists():
            CHEMIN_BD.unlink()
        initialiser_base()

        connexion = get_connexion()
        connexion.execute("INSERT INTO role (nom) VALUES ('Administrateur'), ('Réceptionniste'), ('Comptable')")
        connexion.execute(
            "INSERT INTO utilisateur (nom, login, password_hash, id_role) VALUES ('Admin', 'admin', ?, 1)",
            (hasher_mot_de_passe("admin1234"),)
        )
        connexion.execute("INSERT INTO client (nom, prenom) VALUES ('Rakoto', 'Jean')")
        connexion.execute(
            "INSERT INTO categorie_chambre (libelle, capacite, tarif_base) VALUES ('Simple', 1, 80000), ('Double', 2, 120000)"
        )
        connexion.execute("INSERT INTO chambre (numero, id_categorie, etage) VALUES ('101', 1, 1), ('102', 2, 1)")
        connexion.execute("INSERT INTO service_hotel (libelle, prix) VALUES ('Petit-déjeuner', 15000)")
        connexion.commit()
        connexion.close()

        self.definir_role("Administrateur")
        self.reservations = ReservationService()

    def definir_role(self, role):
        session.utilisateur.update(id=1, nom="Test", role=role)

    def reserver(self, chambre=2, arrivee="2026-12-01", depart="2026-12-05", adultes=2):
        return self.reservations.creer_reservation(1, chambre, arrivee, depart, adultes, 0, 1)

    def id_reservation(self, code):
        connexion = get_connexion()
        resultat = connexion.execute("SELECT id_reservation FROM reservation WHERE code = ?", (code,)).fetchone()
        connexion.close()
        return resultat[0]


class TestReservations(BaseTest):

    def test_reservation_valide(self):
        self.assertEqual(self.reserver(), "RES-0001")

    def test_chevauchement_refuse(self):
        self.reserver(arrivee="2026-12-01", depart="2026-12-05")
        with self.assertRaises(ValueError):
            self.reserver(arrivee="2026-12-03", depart="2026-12-07")

    def test_depart_et_arrivee_le_meme_jour_acceptes(self):
        self.reserver(arrivee="2026-12-01", depart="2026-12-05")
        self.assertEqual(self.reserver(arrivee="2026-12-05", depart="2026-12-08"), "RES-0002")

    def test_capacite_depassee_refusee(self):
        with self.assertRaises(ValueError):
            self.reserver(chambre=1, adultes=2)

    def test_depart_avant_arrivee_refuse(self):
        with self.assertRaises(ValueError):
            self.reserver(arrivee="2026-12-10", depart="2026-12-08")

    def test_reservation_annulee_ne_bloque_plus(self):
        code = self.reserver()
        self.reservations.annuler(self.id_reservation(code), 1)
        self.assertEqual(self.reserver(), "RES-0002")


class TestSejour(BaseTest):

    def reservation_en_cours(self):
        aujourdhui = date.today().isoformat()
        apres_demain = (date.today() + timedelta(days=2)).isoformat()
        code = self.reserver(arrivee=aujourdhui, depart=apres_demain)
        id_reservation = self.id_reservation(code)
        self.reservations.faire_checkin(id_reservation, 1)
        return id_reservation

    def test_checkin_occupe_la_chambre(self):
        self.reservation_en_cours()
        connexion = get_connexion()
        statut = connexion.execute("SELECT statut FROM chambre WHERE id_chambre = 2").fetchone()[0]
        connexion.close()
        self.assertEqual(statut, "occupee")

    def test_paiement_superieur_au_reste_refuse(self):
        id_reservation = self.reservation_en_cours()
        with self.assertRaises(ValueError):
            PaiementService().enregistrer_paiement(id_reservation, 999999999, "especes", "", 1)

    def test_checkout_refuse_si_solde_impaye(self):
        id_reservation = self.reservation_en_cours()
        with self.assertRaises(ValueError):
            self.reservations.faire_checkout(id_reservation, 1)

    def test_checkout_complet_avec_facture(self):
        id_reservation = self.reservation_en_cours()
        ConsommationService().ajouter_consommation(id_reservation, 1, 2, 1)

        paiements = PaiementService()
        total = paiements.situation(id_reservation)["total"]
        self.assertEqual(total, 2 * 120000 + 2 * 15000)

        paiements.enregistrer_paiement(id_reservation, total, "especes", "", 1)
        numero = self.reservations.faire_checkout(id_reservation, 1)
        self.assertTrue(numero.startswith("FAC-"))

        connexion = get_connexion()
        statut_chambre = connexion.execute("SELECT statut FROM chambre WHERE id_chambre = 2").fetchone()[0]
        connexion.close()
        self.assertEqual(statut_chambre, "nettoyage")


class TestDroits(BaseTest):

    def test_receptionniste_ne_peut_pas_creer_un_compte(self):
        self.definir_role("Réceptionniste")
        with self.assertRaises(ValueError):
            UtilisateurService().creer_utilisateur("Intrus", "intrus", "motdepasse1", 1, 1)

    def test_comptable_ne_peut_pas_faire_de_check_in(self):
        code = self.reserver()
        self.definir_role("Comptable")
        with self.assertRaises(ValueError):
            self.reservations.faire_checkin(self.id_reservation(code), 1)

    def test_receptionniste_peut_reserver(self):
        self.definir_role("Réceptionniste")
        self.assertEqual(self.reserver(), "RES-0001")


class TestSecurite(BaseTest):

    def test_mot_de_passe_jamais_stocke_en_clair(self):
        connexion = get_connexion()
        stocke = connexion.execute("SELECT password_hash FROM utilisateur WHERE login = 'admin'").fetchone()[0]
        connexion.close()
        self.assertNotIn("admin1234", stocke)
        self.assertTrue(verifier_mot_de_passe("admin1234", stocke))
        self.assertFalse(verifier_mot_de_passe("autre", stocke))

    def test_connexion_correcte_et_incorrecte(self):
        auth = AuthService()
        self.assertEqual(auth.authentifier("admin", "admin1234")["role"], "Administrateur")
        with self.assertRaises(ValueError):
            auth.authentifier("admin", "faux")

    def test_cle_etrangere_active(self):
        connexion = get_connexion()
        with self.assertRaises(sqlite3.IntegrityError):
            connexion.execute(
                "INSERT INTO chambre (numero, id_categorie, etage) VALUES ('999', 999, 1)"
            )
        connexion.close()


class TestSauvegarde(BaseTest):

    def test_sauvegarde_puis_restauration(self):
        self.reserver()
        copie = SauvegardeService().sauvegarder()

        # On simule une perte de données, puis on restaure depuis la copie.
        connexion = get_connexion()
        connexion.execute("DELETE FROM reservation")
        connexion.commit()
        connexion.close()

        source = sqlite3.connect(copie)
        destination = get_connexion()
        source.backup(destination)
        source.close()

        nombre = destination.execute("SELECT COUNT(*) FROM reservation").fetchone()[0]
        destination.close()
        self.assertEqual(nombre, 1)


if __name__ == "__main__":
    unittest.main()