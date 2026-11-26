import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.sauvegarde_service import SauvegardeService
from services.utilisateur_service import UtilisateurService
from views.formulaire_utilisateur import FormulaireUtilisateur

IVOIRE = "#F4F1EA"


class PageParametres(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = UtilisateurService()
        self.sauvegarde = SauvegardeService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Paramètres", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        tk.Label(self, text="Comptes utilisateurs", bg=IVOIRE,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16)

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16, pady=6)
        ttk.Button(barre, text="+ Nouvel utilisateur",
                   command=self.ouvrir_formulaire).pack(side="left")
        ttk.Button(barre, text="Activer / Désactiver",
                   command=self.basculer).pack(side="left", padx=8)

        colonnes = ("id", "nom", "login", "role", "actif")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings", height=8)
        titres = {"id": "ID", "nom": "Nom", "login": "Identifiant", "role": "Rôle", "actif": "Actif"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=150)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("actif", width=70, anchor="center")
        self.tableau.pack(fill="x", padx=16, pady=6)

        tk.Label(self, text="Sauvegarde", bg=IVOIRE,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(16, 0))
        ttk.Button(self, text="Sauvegarder la base maintenant",
                   command=self.sauvegarder).pack(anchor="w", padx=16, pady=6)

    def rafraichir(self):
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)

        for u in self.service.lister_utilisateurs():
            self.tableau.insert("", "end", values=(u[0], u[1], u[2], u[3], "Oui" if u[4] else "Non"))

    def utilisateur_selectionne(self):
        selection = self.tableau.selection()
        if not selection:
            return None
        return int(self.tableau.item(selection[0], "values")[0])

    def ouvrir_formulaire(self):
        FormulaireUtilisateur(self.winfo_toplevel(), self.service, self.rafraichir)

    def basculer(self):
        try:
            self.service.basculer_actif(self.utilisateur_selectionne(), session.utilisateur["id"])
        except ValueError as erreur:
            messagebox.showerror("Action impossible", str(erreur))
            return
        self.rafraichir()

    def sauvegarder(self):
        try:
            chemin = self.sauvegarde.sauvegarder()
        except ValueError as erreur:
            messagebox.showerror("Sauvegarde impossible", str(erreur))
            return
        messagebox.showinfo("Sauvegarde", f"Sauvegarde créée :\n{chemin}")