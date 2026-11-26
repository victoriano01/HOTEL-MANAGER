import tkinter as tk
from tkinter import ttk, messagebox

class FormulaireClient(tk.Toplevel):
    def __init__(self, parent, service, apres_enregistrement):
        super().__init__(parent)
        self.service = service
        self.apres_enregistrement = apres_enregistrement

        self.title("Nouveau client")
        self.resizable(False,False)
        self.transient(parent)
        self.grab_set()

        champs = [("Nom *", "nom"), ("Prénom *", "prenom"),
                  ("Téléphone", "telephone"), ("E-mail", "email"),
                  ("Adresse", "adresse")]
        
        self.entrees = {}
        for i, (libelle, cle) in enumerate(champs):
            ttk.Label(self, text=libelle).grid(row=i, column=0, sticky="w", padx=16, pady=6)
            entree = ttk.Entry(self, width=35)
            entree.grid(row=i, column=1, padx=16, pady=6)
            self.entrees[cle] = entree
        
        self.entrees["nom"].focus()

        boutons = ttk.Frame(self)
        boutons.grid(row=len(champs), column=0, columnspan=2, pady=12)
        ttk.Button(boutons, text="Enregistrer", command=self.enregistrer).pack(side="left", padx=6)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=6)

        self.bind("<Return>", lambda e: self.enregistrer())

    def enregistrer(self):
        valeurs = {cle: entree.get() for cle, entree in self.entrees.items()}
        try:
            self.service.creer_client(**valeurs)
        except ValueError as erreur:
            messagebox.showerror("Erreur de saisie", str(erreur), parent=self)
            return

        self.apres_enregistrement()
        self.destroy()