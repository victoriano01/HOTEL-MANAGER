import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.paiement_service import MODES


def format_ar(montant):
    return f"{montant:,}".replace(",", " ") + " Ar"


class FenetrePaiements(tk.Toplevel):
    def __init__(self, parent, service, id_reservation):
        super().__init__(parent)
        self.service = service
        self.id_reservation = id_reservation

        self.title("Paiements")
        self.geometry("640x560")
        self.transient(parent)
        self.grab_set()

        self.resume = tk.Label(self, justify="left", anchor="w", font=("Segoe UI", 11))
        self.resume.pack(fill="x", padx=16, pady=12)

        colonnes = ("id", "date", "montant", "mode", "reference", "statut")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings", height=8)
        for col in colonnes:
            self.tableau.heading(col, text=col.capitalize())
            self.tableau.column(col, width=100)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.pack(fill="both", expand=True, padx=16)

        formulaire = ttk.Frame(self)
        formulaire.pack(fill="x", padx=16, pady=12)

        ttk.Label(formulaire, text="Montant (Ar)").grid(row=0, column=0, sticky="w", pady=4)
        self.montant = ttk.Entry(formulaire, width=20)
        self.montant.grid(row=0, column=1, padx=8, pady=4)

        ttk.Label(formulaire, text="Mode").grid(row=1, column=0, sticky="w", pady=4)
        self.mode = ttk.Combobox(formulaire, values=list(MODES), state="readonly", width=18)
        self.mode.grid(row=1, column=1, padx=8, pady=4)

        ttk.Label(formulaire, text="Référence").grid(row=2, column=0, sticky="w", pady=4)
        self.reference = ttk.Entry(formulaire, width=20)
        self.reference.grid(row=2, column=1, padx=8, pady=4)

        ttk.Button(formulaire, text="Ajouter le paiement",
                   command=self.ajouter).grid(row=3, column=0, columnspan=2, pady=8)

        self.rafraichir()

    def rafraichir(self):
        s = self.service.situation(self.id_reservation)
        self.resume.config(text=(
            f"Réservation {s['code']} · {s['nuits']} nuit(s)\n"
            f"Hébergement : {format_ar(s['total_hebergement'])}\n"
            f"Services : {format_ar(s['total_services'])}\n"
            f"Total : {format_ar(s['total'])}\n"
            f"Payé : {format_ar(s['paye'])}\n"
            f"Reste à payer : {format_ar(s['reste'])}   —   {s['etat']}"
        ))

        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        for paiement in self.service.lister_paiements(self.id_reservation):
            self.tableau.insert("", "end", values=paiement)

    def ajouter(self):
        try:
            self.service.enregistrer_paiement(
                self.id_reservation, self.montant.get(), self.mode.get(),
                self.reference.get(), session.utilisateur["id"]
            )
        except ValueError as erreur:
            messagebox.showerror("Paiement refusé", str(erreur), parent=self)
            return

        self.montant.delete(0, "end")
        self.reference.delete(0, "end")
        self.rafraichir()