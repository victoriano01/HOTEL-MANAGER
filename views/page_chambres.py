import tkinter as tk
from tkinter import ttk

from services.chambre_service import ChambreService
from views.formulaire_chambre import FormulaireChambre

IVOIRE = "#F4F1EA"

COULEURS_STATUT = {
    "disponible": "#DFF2E1",
    "occupee": "#DCE8F7",
    "nettoyage": "#FFF1D0",
    "maintenance": "#F8D9D7",
}


class PageChambres(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = ChambreService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Chambres", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16)
        ttk.Button(barre, text="+ Nouvelle chambre",
                   command=self.ouvrir_formulaire).pack(side="left")

        colonnes = ("id", "numero", "categorie", "etage", "tarif", "statut")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings")

        for col in colonnes:
            self.tableau.heading(col, text=col.capitalize())
            self.tableau.column(col, width=130)
        self.tableau.column("id", width=50, anchor="center")

        for statut, couleur in COULEURS_STATUT.items():
            self.tableau.tag_configure(statut, background=couleur)

        self.tableau.pack(fill="both", expand=True, padx=16, pady=8)

    def ouvrir_formulaire(self):
        FormulaireChambre(self.winfo_toplevel(), self.service, self.rafraichir)

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for chambre in self.service.lister_chambres():
            statut = chambre[5]
            self.tableau.insert("", "end", values=chambre, tags=(statut,))