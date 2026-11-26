import tkinter as tk
from tkinter import ttk, messagebox

from app import session


class FormulaireUtilisateur(tk.Toplevel):
    def __init__(self, parent, service, apres_enregistrement):
        super().__init__(parent)
        self.service = service
        self.apres_enregistrement = apres_enregistrement

        self.title("Nouvel utilisateur")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.roles = {r[1]: r[0] for r in service.lister_roles()}

        ttk.Label(self, text="Nom *").grid(row=0, column=0, sticky="w", padx=16, pady=6)
        self.nom = ttk.Entry(self, width=35)
        self.nom.grid(row=0, column=1, padx=16, pady=6)

        ttk.Label(self, text="Identifiant *").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.login = ttk.Entry(self, width=35)
        self.login.grid(row=1, column=1, padx=16, pady=6)

        ttk.Label(self, text="Mot de passe *").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.mdp = ttk.Entry(self, width=35, show="•")
        self.mdp.grid(row=2, column=1, padx=16, pady=6)

        ttk.Label(self, text="Rôle *").grid(row=3, column=0, sticky="w", padx=16, pady=6)
        self.role = ttk.Combobox(self, values=list(self.roles.keys()), state="readonly", width=32)
        self.role.grid(row=3, column=1, padx=16, pady=6)

        boutons = ttk.Frame(self)
        boutons.grid(row=4, column=0, columnspan=2, pady=12)
        ttk.Button(boutons, text="Enregistrer", command=self.enregistrer).pack(side="left", padx=6)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=6)

        self.nom.focus()
        self.bind("<Return>", lambda e: self.enregistrer())

    def enregistrer(self):
        try:
            self.service.creer_utilisateur(
                self.nom.get(), self.login.get(), self.mdp.get(),
                self.roles.get(self.role.get()), session.utilisateur["id"]
            )
        except ValueError as erreur:
            messagebox.showerror("Erreur de saisie", str(erreur), parent=self)
            return

        self.apres_enregistrement()
        self.destroy()