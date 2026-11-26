import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.chambre_service import ChambreService
from services.entretien_service import EntretienService
from views.formulaire_tache import FormulaireTache

IVOIRE = "#F4F1EA"

COULEURS_STATUT = {
    "a_faire": "#FFF1D0",
    "en_cours": "#DCE8F7",
    "termine": "#E5E5E5",
}


class PageEntretien(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = EntretienService()
        self.chambre_service = ChambreService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Entretien", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16)
        ttk.Button(barre, text="+ Nouvelle tâche",
                   command=self.ouvrir_formulaire).pack(side="left")
        ttk.Button(barre, text="Démarrer",
                   command=self.demarrer).pack(side="left", padx=8)
        ttk.Button(barre, text="Terminer",
                   command=self.terminer).pack(side="left")

        colonnes = ("id", "chambre", "type", "description", "creation", "fin", "statut")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings")
        titres = {"id": "ID", "chambre": "Chambre", "type": "Type", "description": "Description",
                  "creation": "Créée le", "fin": "Terminée le", "statut": "Statut"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=110)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("description", width=240)

        for statut, couleur in COULEURS_STATUT.items():
            self.tableau.tag_configure(statut, background=couleur)

        self.tableau.pack(fill="both", expand=True, padx=16, pady=8)

    def tache_selectionnee(self):
        selection = self.tableau.selection()
        if not selection:
            return None
        return int(self.tableau.item(selection[0], "values")[0])

    def ouvrir_formulaire(self):
        FormulaireTache(self.winfo_toplevel(), self.service,
                        self.chambre_service.lister_chambres(), self.rafraichir)

    def demarrer(self):
        try:
            self.service.demarrer(self.tache_selectionnee())
        except ValueError as erreur:
            messagebox.showerror("Action impossible", str(erreur))
            return
        self.rafraichir()

    def terminer(self):
        try:
            self.service.terminer(self.tache_selectionnee(), session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Action impossible", str(erreur))
            return
        self.rafraichir()

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for tache in self.service.lister_taches():
            valeurs = ["" if v is None else v for v in tache]
            self.tableau.insert("", "end", values=valeurs, tags=(tache[6],))