import tkinter as tk
from tkinter import ttk, messagebox

from app import session


def format_ar(montant):
    return f"{montant:,}".replace(",", " ") + " Ar"


class FenetreConsommations(tk.Toplevel):
    def __init__(self, parent, service, id_reservation):
        super().__init__(parent)
        self.service = service
        self.id_reservation = id_reservation

        self.title("Consommations du séjour")
        self.geometry("680x520")
        self.transient(parent)
        self.grab_set()

        self.services = {f"{s[1]} ({format_ar(s[2])})": s[0] for s in service.lister_services()}

        self.total = tk.Label(self, anchor="w", font=("Segoe UI", 11, "bold"))
        self.total.pack(fill="x", padx=16, pady=12)

        colonnes = ("id", "date", "service", "quantite", "prix", "total")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings", height=8)
        titres = {"id": "ID", "date": "Date", "service": "Service", "quantite": "Qté",
                  "prix": "Prix unit.", "total": "Total"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=100)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("quantite", width=50, anchor="center")
        self.tableau.pack(fill="both", expand=True, padx=16)

        formulaire = ttk.Frame(self)
        formulaire.pack(fill="x", padx=16, pady=12)

        ttk.Label(formulaire, text="Service").grid(row=0, column=0, sticky="w", pady=4)
        self.choix = ttk.Combobox(formulaire, values=list(self.services.keys()),
                                  state="readonly", width=32)
        self.choix.grid(row=0, column=1, padx=8, pady=4)

        ttk.Label(formulaire, text="Quantité").grid(row=1, column=0, sticky="w", pady=4)
        self.quantite = ttk.Entry(formulaire, width=10)
        self.quantite.insert(0, "1")
        self.quantite.grid(row=1, column=1, sticky="w", padx=8, pady=4)

        ttk.Button(formulaire, text="Ajouter la consommation",
                   command=self.ajouter).grid(row=2, column=0, columnspan=2, pady=8)

        self.rafraichir()

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        total = 0
        for conso in self.service.lister_consommations(self.id_reservation):
            self.tableau.insert("", "end", values=conso)
            total += conso[5]

        self.total.config(text=f"Total des services : {format_ar(total)}")

    def ajouter(self):
        try:
            self.service.ajouter_consommation(
                self.id_reservation, self.services.get(self.choix.get()),
                self.quantite.get(), session.utilisateur["id"]
            )
        except ValueError as erreur:
            messagebox.showerror("Consommation refusée", str(erreur), parent=self)
            return

        self.quantite.delete(0, "end")
        self.quantite.insert(0, "1")
        self.rafraichir()