import tkinter as tk
from tkinter import ttk, messagebox


class FormulaireChambre(tk.Toplevel):
    def __init__(self, parent, service, apres_enregistrement):
        super().__init__(parent)
        self.service = service
        self.apres_enregistrement = apres_enregistrement

        self.title("Nouvelle chambre")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # {"Simple": 1, "Double": 2, "Suite": 3}
        self.categories = {c[1]: c[0] for c in service.lister_categories()}

        ttk.Label(self, text="Numéro *").grid(row=0, column=0, sticky="w", padx=16, pady=6)
        self.numero = ttk.Entry(self, width=35)
        self.numero.grid(row=0, column=1, padx=16, pady=6)

        ttk.Label(self, text="Catégorie *").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.categorie = ttk.Combobox(self, values=list(self.categories.keys()),
                                      state="readonly", width=32)
        self.categorie.grid(row=1, column=1, padx=16, pady=6)

        ttk.Label(self, text="Étage *").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.etage = ttk.Entry(self, width=35)
        self.etage.grid(row=2, column=1, padx=16, pady=6)

        self.numero.focus()

        boutons = ttk.Frame(self)
        boutons.grid(row=3, column=0, columnspan=2, pady=12)
        ttk.Button(boutons, text="Enregistrer", command=self.enregistrer).pack(side="left", padx=6)
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=6)

        self.bind("<Return>", lambda e: self.enregistrer())

    def enregistrer(self):
        id_categorie = self.categories.get(self.categorie.get())
        try:
            self.service.creer_chambre(self.numero.get(), id_categorie, self.etage.get())
        except ValueError as erreur:
            messagebox.showerror("Erreur de saisie", str(erreur), parent=self)
            return

        self.apres_enregistrement()
        self.destroy()