import tkinter as tk
from tkinter import ttk

from services.client_service import ClientService
from views.formulaire_client import FormulaireClient

IVOIRE = "#F4F1EA"


class PageClients(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = ClientService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Clients", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16)
        ttk.Button(barre, text="+ Nouveau client",
                   command=self.ouvrir_formulaire).pack(side="left")

        colonnes = ("id", "nom", "prenom", "telephone", "email", "adresse")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings")

        for col in colonnes:
            self.tableau.heading(col, text=col.capitalize())
            self.tableau.column(col, width=130)
        self.tableau.column("id", width=50, anchor="center")

        self.tableau.pack(fill="both", expand=True, padx=16, pady=8)

    def ouvrir_formulaire(self):
        FormulaireClient(self.winfo_toplevel(), self.service, self.rafraichir)

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for client in self.service.lister_clients():
            self.tableau.insert("", "end", values=client)