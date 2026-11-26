import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk, messagebox

from app import session


class FormulaireReservation(tk.Toplevel):
    def __init__(self, parent, service, clients, chambres, apres_enregistrement):
        super().__init__(parent)
        self.service = service
        self.apres_enregistrement = apres_enregistrement

        self.title("Nouvelle réservation")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.clients = {f"{c[1]} {c[2]} (n°{c[0]})": c[0] for c in clients}
        self.chambres = {f"{ch[1]} - {ch[2]} ({ch[4]} Ar/nuit)": ch[0] for ch in chambres}

        ttk.Label(self, text="Client *").grid(row=0, column=0, sticky="w", padx=16, pady=6)
        self.client = ttk.Combobox(self, values=list(self.clients.keys()), state="readonly", width=38)
        self.client.grid(row=0, column=1, padx=16, pady=6)

        ttk.Label(self, text="Chambre *").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.chambre = ttk.Combobox(self, values=list(self.chambres.keys()), state="readonly", width=38)
        self.chambre.grid(row=1, column=1, padx=16, pady=6)

        ttk.Label(self, text="Arrivée * (AAAA-MM-JJ)").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.arrivee = ttk.Entry(self, width=41)
        self.arrivee.insert(0, date.today().isoformat())
        self.arrivee.grid(row=2, column=1, padx=16, pady=6)

        ttk.Label(self, text="Départ * (AAAA-MM-JJ)").grid(row=3, column=0, sticky="w", padx=16, pady=6)
        self.depart = ttk.Entry(self, width=41)
        self.depart.insert(0, (date.today() + timedelta(days=1)).isoformat())
        self.depart.grid(row=3, column=1, padx=16, pady=6)

        ttk.Label(self, text="Adultes *").grid(row=4, column=0, sticky="w", padx=16, pady=6)
        self.adultes = ttk.Entry(self, width=41)
        self.adultes.insert(0, "1")
        self.adultes.grid(row=4, column=1, padx=16, pady=6)

        ttk.Label(self, text="Enfants").grid(row=5, column=0, sticky="w", padx=16, pady=6)
        self.enfants = ttk.Entry(self, width=41)
        self.enfants.insert(0, "0")
        self.enfants.grid(row=5, column=1, padx=16, pady=6)

        ttk.Label(self, text="Notes").grid(row=6, column=0, sticky="w", padx=16, pady=6)
        self.notes = ttk.Entry(self, width=41)
        self.notes.grid(row=6, column=1, padx=16, pady=6)

        boutons = ttk.Frame(self)
        boutons.grid(row=7, column=0, columnspan=2, pady=12)
        ttk.Button(boutons, text="Enregistrer", command=self.enregistrer).pack(side="left", padx=6)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=6)

    def enregistrer(self):
        try:
            code = self.service.creer_reservation(
                id_client=self.clients.get(self.client.get()),
                id_chambre=self.chambres.get(self.chambre.get()),
                date_arrivee=self.arrivee.get(),
                date_depart=self.depart.get(),
                nb_adultes=self.adultes.get(),
                nb_enfants=self.enfants.get(),
                cree_par=session.utilisateur["id"],
                notes=self.notes.get().strip(),
            )
        except ValueError as erreur:
            messagebox.showerror("Réservation refusée", str(erreur), parent=self)
            return

        messagebox.showinfo("Réservation créée", f"Code de la réservation : {code}", parent=self)
        self.apres_enregistrement()
        self.destroy()