import tkinter as tk
from views.page_clients import PageClients
from views.page_chambres import PageChambres
from views.page_reservations import PageReservations
from views.page_entretien import PageEntretien
from app import session
from app.permissions import pages_autorisees
from views.page_parametres import PageParametres
from views.page_accueil import PageAccueil
from views.page_services import PageServices
from views.page_rapports import PageRapports
from views.page_paiements import PagePaiements

BLEU_NUIT = "#17324D"
IVOIRE = "#F4F1EA"
GRIS_CLAIR = "#EEF3F7"


class FenetrePrincipale(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HOTEL MANAGER")
        self.geometry("1280x720")
        self.minsize(1000, 600)
        self.configure(bg=IVOIRE)

        self.creer_barre_laterale()
        self.creer_barre_etat()
        self.creer_zone_contenu()
        self.afficher_page("Accueil")
        self.deconnexion = False

    def deconnecter(self):
        session.utilisateur.update(id=None, nom=None, role=None)
        self.deconnexion = True
        self.destroy()

    def creer_barre_laterale(self):
        self.barre = tk.Frame(self, bg=BLEU_NUIT, width=200)
        self.barre.pack(side="left", fill="y")
        self.barre.pack_propagate(False)

        tk.Label(self.barre, text="HOTEL MANAGER", bg=BLEU_NUIT, fg="white",
                 font=("Segoe UI", 14, "bold")).pack(pady=20)

        rubriques = ["Accueil", "Réservations", "Chambres", "Clients",
                     "Paiements", "Services", "Entretien", "Rapports", "Paramètres"]
        autorisees = pages_autorisees(session.utilisateur["role"])

        for nom in rubriques:
            if nom not in autorisees:
                continue
            tk.Button(self.barre, text=nom, bg=BLEU_NUIT, fg="white",
                      relief="flat", anchor="w", padx=20,
                      font=("Segoe UI", 10),
                      command=lambda n=nom: self.afficher_page(n)).pack(fill="x", pady=2)


        tk.Label(self.barre,
                 text=f"{session.utilisateur['nom']}\n{session.utilisateur['role']}",
                 bg=BLEU_NUIT, fg="white", font=("Segoe UI", 9)).pack(side="bottom", pady=16)
        
        tk.Button(self.barre, text="Déconnexion", bg=BLEU_NUIT, fg="white",
                  relief="flat", anchor="w", padx=20,
                  font=("Segoe UI", 10), command=self.deconnecter
                  ).pack(side="bottom", fill="x", pady=10)

    def creer_barre_etat(self):
        self.etat = tk.Label(self, text="Prêt", anchor="w", bg=GRIS_CLAIR,
                             font=("Segoe UI", 9))
        self.etat.pack(side="bottom", fill="x")

    def creer_zone_contenu(self):
        self.contenu = tk.Frame(self, bg=IVOIRE)
        self.contenu.pack(side="top", fill="both", expand=True)

    def afficher_page(self, nom):
        for widget in self.contenu.winfo_children():
            widget.destroy()

        if nom == "Accueil":
            PageAccueil(self.contenu).pack(fill="both", expand=True)
        elif nom == "Clients":
            PageClients(self.contenu).pack(fill="both", expand=True)
        elif nom == "Chambres":
            PageChambres(self.contenu).pack(fill="both", expand=True)
        elif nom == "Réservations":
            PageReservations(self.contenu).pack(fill="both", expand=True)
        elif nom == "Entretien":
            PageEntretien(self.contenu).pack(fill="both", expand=True)
        elif nom == "Paramètres":
            PageParametres(self.contenu).pack(fill="both", expand=True)
        elif nom == "Services":
            PageServices(self.contenu).pack(fill="both", expand=True)
        elif nom == "Rapports":
            PageRapports(self.contenu).pack(fill="both", expand=True)
        elif nom == "Paiements":
            PagePaiements(self.contenu).pack(fill="both", expand=True)
        else:
            tk.Label(self.contenu, text=nom, bg=IVOIRE,
                     font=("Segoe UI", 22, "bold")).pack(pady=40)
            

        self.etat.config(text=f"Page : {nom}")