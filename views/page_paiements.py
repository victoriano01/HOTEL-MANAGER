import tkinter as tk
from tkinter import ttk, messagebox

from services.paiement_service import PaiementService
from views.fenetre_paiements import FenetrePaiements, format_ar

IVOIRE = "#F4F1EA"
FILTRES = ("Tous", "Non payé", "Partiel", "Payé")


class PagePaiements(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=IVOIRE)
        self.service = PaiementService()
        self.creer_widgets()
        self.rafraichir()

    def creer_widgets(self):
        tk.Label(self, text="Paiements", bg=IVOIRE,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=16, pady=(16, 8))

        barre = tk.Frame(self, bg=IVOIRE)
        barre.pack(fill="x", padx=16, pady=6)

        tk.Label(barre, text="État :", bg=IVOIRE).pack(side="left")
        self.filtre = ttk.Combobox(barre, values=FILTRES, state="readonly", width=12)
        self.filtre.current(0)
        self.filtre.pack(side="left", padx=(4, 12))
        self.filtre.bind("<<ComboboxSelected>>", lambda e: self.rafraichir())

        ttk.Button(barre, text="Voir / enregistrer les paiements",
                   command=self.ouvrir_paiements).pack(side="left")

        colonnes = ("id", "code", "client", "chambre", "total", "paye", "reste", "etat")
        self.tableau = ttk.Treeview(self, columns=colonnes, show="headings", height=16)
        titres = {"id": "ID", "code": "Réservation", "client": "Client", "chambre": "Chambre",
                  "total": "Total", "paye": "Payé", "reste": "Reste", "etat": "État"}
        for col in colonnes:
            self.tableau.heading(col, text=titres[col])
            self.tableau.column(col, width=110)
        self.tableau.column("id", width=40, anchor="center")
        self.tableau.column("client", width=180)
        self.tableau.column("chambre", width=70, anchor="center")
        for col in ("total", "paye", "reste"):
            self.tableau.column(col, anchor="e")
        self.tableau.tag_configure("non_paye", foreground="#B3261E")
        self.tableau.tag_configure("partiel", foreground="#B26A00")
        self.tableau.tag_configure("paye", foreground="#2E7D32")
        self.tableau.pack(fill="both", expand=True, padx=16, pady=6)
        self.tableau.bind("<Double-1>", lambda e: self.ouvrir_paiements())

        self.total_reste = tk.Label(self, text="", bg=IVOIRE, font=("Segoe UI", 11, "bold"))
        self.total_reste.pack(anchor="w", padx=16, pady=(0, 10))

    def rafraichir(self):
        self.tableau.delete(*self.tableau.get_children())
        choix = self.filtre.get()
        reste_global = 0

        for ligne in self.service.lister_situations():
            id_res, code, client, chambre, total, paye, reste, etat = ligne
            if choix != "Tous" and etat != choix:
                continue
            etiquette = {"Non payé": "non_paye", "Partiel": "partiel", "Payé": "paye"}[etat]
            self.tableau.insert("", "end", tags=(etiquette,),
                                values=(id_res, code, client, chambre,
                                        format_ar(total), format_ar(paye), format_ar(reste), etat))
            reste_global += reste

        self.total_reste.config(text=f"Total restant à encaisser : {format_ar(reste_global)}")

    def ouvrir_paiements(self):
        selection = self.tableau.selection()
        if not selection:
            messagebox.showwarning("Paiements", "Sélectionnez d'abord un séjour dans le tableau.")
            return
        id_reservation = int(self.tableau.item(selection[0], "values")[0])
        fenetre = FenetrePaiements(self.winfo_toplevel(), self.service, id_reservation)
        self.wait_window(fenetre)
        self.rafraichir()