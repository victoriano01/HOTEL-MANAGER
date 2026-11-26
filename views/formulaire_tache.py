import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.entretien_service import TYPES


class FormulaireTache(tk.Toplevel):
    def __init__(self, parent, service, chambres, apres_enregistrement):
        super().__init__(parent)
        self.service = service
        self.apres_enregistrement = apres_enregistrement

        self.title("Nouvelle tâche d'entretien")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.chambres = {f"{ch[1]} - {ch[2]}": ch[0] for ch in chambres}

        ttk.Label(self, text="Chambre *").grid(row=0, column=0, sticky="w", padx=16, pady=6)
        self.chambre = ttk.Combobox(self, values=list(self.chambres.keys()), state="readonly", width=32)
        self.chambre.grid(row=0, column=1, padx=16, pady=6)

        ttk.Label(self, text="Type *").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.type = ttk.Combobox(self, values=list(TYPES), state="readonly", width=32)
        self.type.grid(row=1, column=1, padx=16, pady=6)

        ttk.Label(self, text="Description").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.description = ttk.Entry(self, width=35)
        self.description.grid(row=2, column=1, padx=16, pady=6)

        boutons = ttk.Frame(self)
        boutons.grid(row=3, column=0, columnspan=2, pady=12)
        ttk.Button(boutons, text="Enregistrer", command=self.enregistrer).pack(side="left", padx=6)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=6)

    def enregistrer(self):
        try:
            self.service.creer_tache(
                self.chambres.get(self.chambre.get()), self.type.get(),
                self.description.get(), session.utilisateur["id"]
            )
        except ValueError as erreur:
            messagebox.showerror("Erreur de saisie", str(erreur), parent=self)
            return

        self.apres_enregistrement()
        self.destroy()