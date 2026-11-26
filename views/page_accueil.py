import tkinter as tk
from tkinter import ttk

from services.statistiques_service import StatistiquesService

IVOIRE = "#F4F1EA"
VERT = "#2E8B57"
BLEU = "#3C78A8"
AMBRE = "#D6A64F"
ROUGE = "#C0504D"
TURQUOISE = "#168C8C"
GRIS = "#5C6B7A"


def format_ar(montant):
    return f"{montant:,}".replace(",", " ") + " Ar"


class PageAccueil(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = StatistiquesService()
        self.valeurs = {}
        self.creer_widgets()
        self.rafraichir()

    def creer_carte(self, parent, cle, titre, couleur, ligne, colonne):
        carte = tk.Frame(parent, bg="white", highlightbackground=couleur, highlightthickness=2)
        carte.grid(row=ligne, column=colonne, padx=8, pady=8, sticky="nsew")
        tk.Label(carte, text=titre, bg="white", fg=GRIS, font=("Segoe UI", 10)).pack(pady=(12, 0))
        valeur = tk.Label(carte, text="-", bg="white", fg=couleur, font=("Segoe UI", 22, "bold"))
        valeur.pack(pady=(0, 12), padx=16)
        self.valeurs[cle] = valeur

    def creer_widgets(self):
        entete = tk.Frame(self, bg=IVOIRE)
        entete.pack(fill="x", padx=16, pady=(16, 0))
        tk.Label(entete, text="Tableau de bord", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Button(entete, text="Actualiser", command=self.rafraichir).pack(side="right")

        cartes = tk.Frame(self, bg=IVOIRE)
        cartes.pack(fill="x", padx=8, pady=8)
        for i in range(4):
            cartes.columnconfigure(i, weight=1)

        self.creer_carte(cartes, "disponibles", "Chambres disponibles", VERT, 0, 0)
        self.creer_carte(cartes, "occupees", "Chambres occupées", BLEU, 0, 1)
        self.creer_carte(cartes, "nettoyage", "À nettoyer", AMBRE, 0, 2)
        self.creer_carte(cartes, "maintenance", "En maintenance", ROUGE, 0, 3)
        self.creer_carte(cartes, "taux", "Taux d'occupation", TURQUOISE, 1, 0)
        self.creer_carte(cartes, "a_venir", "Réservations à venir", BLEU, 1, 1)
        self.creer_carte(cartes, "arrivees", "Arrivées du jour", VERT, 1, 2)
        self.creer_carte(cartes, "departs", "Départs du jour", AMBRE, 1, 3)

        recettes = tk.Frame(self, bg=IVOIRE)
        recettes.pack(fill="x", padx=16)
        self.recettes = tk.Label(recettes, text="", bg=IVOIRE, font=("Segoe UI", 12, "bold"))
        self.recettes.pack(anchor="w")

        listes = tk.Frame(self, bg=IVOIRE)
        listes.pack(fill="both", expand=True, padx=16, pady=8)
        listes.columnconfigure(0, weight=1)
        listes.columnconfigure(1, weight=1)

        self.tableau_arrivees = self.creer_liste(listes, "Arrivées du jour", 0)
        self.tableau_departs = self.creer_liste(listes, "Départs du jour", 1)

    def creer_liste(self, parent, titre, colonne):
        cadre = tk.Frame(parent, bg=IVOIRE)
        cadre.grid(row=0, column=colonne, sticky="nsew", padx=(0 if colonne == 0 else 8, 0))
        tk.Label(cadre, text=titre, bg=IVOIRE, font=("Segoe UI", 11, "bold")).pack(anchor="w")

        colonnes = ("code", "client", "chambre")
        tableau = ttk.Treeview(cadre, columns=colonnes, show="headings", height=6)
        for col, largeur in (("code", 90), ("client", 160), ("chambre", 70)):
            tableau.heading(col, text=col.capitalize())
            tableau.column(col, width=largeur)
        tableau.pack(fill="both", expand=True)
        return tableau

    def rafraichir(self):
        d = self.service.tableau_de_bord()

        self.valeurs["disponibles"].config(text=d["disponibles"])
        self.valeurs["occupees"].config(text=d["occupees"])
        self.valeurs["nettoyage"].config(text=d["nettoyage"])
        self.valeurs["maintenance"].config(text=d["maintenance"])
        self.valeurs["taux"].config(text=f"{d['taux_occupation']} %")
        self.valeurs["a_venir"].config(text=d["a_venir"])
        self.valeurs["arrivees"].config(text=len(d["arrivees"]))
        self.valeurs["departs"].config(text=len(d["departs"]))

        if d["recettes_mois"] is None:
            self.recettes.config(text="")
        else:
            self.recettes.config(text=f"Recettes du mois : {format_ar(d['recettes_mois'])}")

        for tableau, lignes in ((self.tableau_arrivees, d["arrivees"]),
                                (self.tableau_departs, d["departs"])):
            for ligne in tableau.get_children():
                tableau.delete(ligne)
            for r in lignes:
                tableau.insert("", "end", values=(r[0], r[1], r[2]))