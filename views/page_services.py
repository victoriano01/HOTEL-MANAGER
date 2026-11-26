import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.catalogue_service import CatalogueService

IVOIRE = "#F4F1EA"


class PageServices(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = CatalogueService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Services de l'hôtel", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        saisie = tk.Frame(self, bg=IVOIRE)
        saisie.pack(fill="x", padx=16, pady=6)

        tk.Label(saisie, text="Nom :", bg=IVOIRE).pack(side="left")
        self.champ_nom = ttk.Entry(saisie, width=25)
        self.champ_nom.pack(side="left", padx=(4, 12))

        tk.Label(saisie, text="Prix (Ar) :", bg=IVOIRE).pack(side="left")
        self.champ_prix = ttk.Entry(saisie, width=12)
        self.champ_prix.pack(side="left", padx=(4, 12))

        ttk.Button(saisie, text="Ajouter", command=self.ajouter).pack(side="left")
        ttk.Button(saisie, text="Modifier le prix", command=self.modifier_prix).pack(side="left", padx=8)
        ttk.Button(saisie, text="Activer / Désactiver", command=self.basculer).pack(side="left")

        colonnes = ("id", "nom", "prix", "actif")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings", height=14)
        titres = {"id": "ID", "nom": "Service", "prix": "Prix (Ar)", "actif": "Actif"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=180)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("prix", anchor="e")
        self.tableau.column("actif", width=70, anchor="center")
        self.tableau.tag_configure("inactif", foreground="gray")
        self.tableau.pack(fill="both", expand=True, padx=16, pady=6)
        self.tableau.bind("<<TreeviewSelect>>", self.remplir_depuis_selection)

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        for s in self.service.lister_services():
            etiquette = () if s[3] else ("inactif",)
            self.tableau.insert("", "end", tags=etiquette,
                                values=(s[0], s[1], f"{s[2]:,}".replace(",", " "), "Oui" if s[3] else "Non"))

    def service_selectionne(self):
        selection = self.tableau.selection()
        if not selection:
            return None
        return int(self.tableau.item(selection[0], "values")[0])

    def remplir_depuis_selection(self, evenement=None):
        selection = self.tableau.selection()
        if not selection:
            return
        valeurs = self.tableau.item(selection[0], "values")
        self.champ_nom.delete(0, "end")
        self.champ_nom.insert(0, valeurs[1])
        self.champ_prix.delete(0, "end")
        self.champ_prix.insert(0, valeurs[2].replace(" ", ""))

    def vider_champs(self):
        self.champ_nom.delete(0, "end")
        self.champ_prix.delete(0, "end")

    def ajouter(self):
        try:
            self.service.ajouter_service(self.champ_nom.get(), self.champ_prix.get(),
                                         session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Ajout impossible", str(erreur))
            return
        self.vider_champs()
        self.rafraichir()

    def modifier_prix(self):
        try:
            self.service.modifier_prix(self.service_selectionne(), self.champ_prix.get(),
                                       session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Modification impossible", str(erreur))
            return
        self.rafraichir()

    def basculer(self):
        try:
            self.service.basculer_actif(self.service_selectionne(), session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Action impossible", str(erreur))
            return
        self.rafraichir()