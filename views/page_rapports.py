import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox

from services.rapport_service import RapportService, TYPES

IVOIRE = "#F4F1EA"


class PageRapports(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = RapportService()
        self.creer_widgets()

    def creer_widgets(self):
        tk.Label(self, text="Rapports", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        filtres = tk.Frame(self, bg=IVOIRE)
        filtres.pack(fill="x", padx=16, pady=6)

        tk.Label(filtres, text="Rapport :", bg=IVOIRE).pack(side="left")
        self.choix_type = ttk.Combobox(filtres, values=TYPES, state="readonly", width=14)
        self.choix_type.current(0)
        self.choix_type.pack(side="left", padx=(4, 12))

        aujourdhui = date.today()
        tk.Label(filtres, text="Du :", bg=IVOIRE).pack(side="left")
        self.champ_debut = ttk.Entry(filtres, width=12)
        self.champ_debut.insert(0, aujourdhui.replace(day=1).isoformat())
        self.champ_debut.pack(side="left", padx=(4, 12))

        tk.Label(filtres, text="Au :", bg=IVOIRE).pack(side="left")
        self.champ_fin = ttk.Entry(filtres, width=12)
        self.champ_fin.insert(0, aujourdhui.isoformat())
        self.champ_fin.pack(side="left", padx=(4, 12))

        ttk.Button(filtres, text="Afficher", command=self.afficher).pack(side="left")
        ttk.Button(filtres, text="Exporter en CSV", command=self.exporter).pack(side="left", padx=8)

        self.resume = tk.Label(self, text="", bg=IVOIRE, font=("Segoe UI", 11, "bold"))
        self.resume.pack(anchor="w", padx=16)

        self.tableau = ttk.Treeview(self, show="headings", height=16)
        self.tableau.pack(fill="both", expand=True, padx=16, pady=6)

    def afficher(self):
        try:
            colonnes, lignes, resume = self.service.generer(
                self.choix_type.get(), self.champ_debut.get(), self.champ_fin.get())
        except ValueError as erreur:
            messagebox.showerror("Rapport impossible", str(erreur))
            return

        self.tableau.delete(*self.tableau.get_children())
        self.tableau["columns"] = colonnes
        for col in colonnes:
            self.tableau.heading(col, text=col)
            self.tableau.column(col, width=140)
        for ligne in lignes:
            self.tableau.insert("", "end", values=ligne)
        self.resume.config(text=resume)

    def exporter(self):
        try:
            chemin = self.service.exporter_csv(
                self.choix_type.get(), self.champ_debut.get(), self.champ_fin.get())
        except ValueError as erreur:
            messagebox.showerror("Export impossible", str(erreur))
            return
        messagebox.showinfo("Export terminé", f"Fichier créé :\n{chemin}")