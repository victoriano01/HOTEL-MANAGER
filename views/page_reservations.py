import tkinter as tk
from tkinter import ttk,messagebox

from services.chambre_service import ChambreService
from services.client_service import ClientService
from services.reservation_service import ReservationService
from views.formulaire_reservation import FormulaireReservation
from app import session
from services.paiement_service import PaiementService
from views.fenetre_paiements import FenetrePaiements
from services.consommation_service import ConsommationService
from views.fenetre_consommations import FenetreConsommations
import os
from services.facture_service import FactureService

IVOIRE = "#F4F1EA"

COULEURS_STATUT = {
    "en_attente": "#FFF1D0",
    "confirmee": "#DFF2E1",
    "en_cours": "#DCE8F7",
    "terminee": "#E5E5E5",
    "annulee": "#F8D9D7",
}


class PageReservations(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = ReservationService()
        self.client_service = ClientService()
        self.chambre_service = ChambreService()
        self.creer_widgets()
        self.rafraichir()
        self.paiement_service = PaiementService()
        self.consommation_service = ConsommationService()
        self.facture_service = FactureService()

    def creer_widgets(self):
        tk.Label(self, text="Réservations", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16)
        ttk.Button(barre, text="+ Nouvelle réservation",
                   command=self.ouvrir_formulaire).pack(side="left")
        
        ttk.Button(barre, text="Check-in",
                   command=self.faire_checkin).pack(side="left", padx=8)

        ttk.Button(barre, text="Check-out",
                   command=self.faire_checkout).pack(side="left", padx=8)
        ttk.Button(barre, text="Annuler la réservation",
                   command=self.annuler).pack(side="left")
        
        ttk.Button(barre, text="Paiements",
                   command=self.ouvrir_paiements).pack(side="left", padx=8)
        
        ttk.Button(barre, text="Consommations",
                   command=self.ouvrir_consommations).pack(side="left")
        ttk.Button(barre, text="Facture PDF",
                   command=self.ouvrir_facture).pack(side="left", padx=8)

        colonnes = ("id", "code", "client", "chambre", "arrivee", "depart",
                    "personnes", "tarif_nuit", "statut")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings")

        titres = {"id": "ID", "code": "Code", "client": "Client", "chambre": "Chambre",
                  "arrivee": "Arrivée", "depart": "Départ", "personnes": "Pers.",
                  "tarif_nuit": "Tarif/nuit", "statut": "Statut"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=110)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("personnes", width=60, anchor="center")
        self.tableau.column("client", width=180)

        for statut, couleur in COULEURS_STATUT.items():
            self.tableau.tag_configure(statut, background=couleur)

        self.tableau.pack(fill="both", expand=True, padx=16, pady=8)

    def ouvrir_formulaire(self):
        FormulaireReservation(
            self.winfo_toplevel(), self.service,
            self.client_service.lister_clients(),
            self.chambre_service.lister_chambres(),
            self.rafraichir,
        )

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for reservation in self.service.lister_reservations():
            statut = reservation[8]
            self.tableau.insert("", "end", values=reservation, tags=(statut,))

    def reservation_selectionnee(self):
        selection = self.tableau.selection()
        if not selection:
            return None
        return int(self.tableau.item(selection[0], "values")[0])

    def faire_checkin(self):
        try:
            self.service.faire_checkin(self.reservation_selectionnee(),
                                       session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Check-in impossible", str(erreur))
            return

        messagebox.showinfo("Check-in", "Check-in effectué : la chambre est maintenant occupée.")
        self.rafraichir()

    def annuler(self):
        id_reservation = self.reservation_selectionnee()
        if id_reservation is None:
            messagebox.showwarning("Sélection", "Sélectionnez une réservation dans la liste.")
            return
        if not messagebox.askyesno("Confirmation", "Annuler cette réservation ?"):
            return

        try:
            self.service.annuler(id_reservation, session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Annulation impossible", str(erreur))
            return

        self.rafraichir()

    def ouvrir_paiements(self):
        id_reservation = self.reservation_selectionnee()
        if id_reservation is None:
            messagebox.showwarning("Sélection", "Sélectionnez une réservation dans la liste.")
            return
        FenetrePaiements(self.winfo_toplevel(), self.paiement_service, id_reservation)

    def ouvrir_consommations(self):
        id_reservation = self.reservation_selectionnee()
        if id_reservation is None:
            messagebox.showwarning("Sélection", "Sélectionnez une réservation dans la liste.")
            return
        FenetreConsommations(self.winfo_toplevel(), self.consommation_service, id_reservation)


    def faire_checkout(self):
        try:
            numero = self.service.faire_checkout(self.reservation_selectionnee(),
                                                 session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Check-out impossible", str(erreur))
            return

        messagebox.showinfo("Check-out", f"Check-out effectué.\nFacture émise : {numero}")
        self.rafraichir()

    def ouvrir_facture(self):
        try:
            chemin = self.facture_service.generer_pdf(self.reservation_selectionnee())
        except ValueError as erreur:
            messagebox.showerror("Facture impossible", str(erreur))
            return

        try:
            os.startfile(chemin)
        except (AttributeError, OSError):
            messagebox.showinfo("Facture", f"Facture créée :\n{chemin}")