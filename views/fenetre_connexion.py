import tkinter as tk
from tkinter import ttk, messagebox

from app import session
from services.auth_service import AuthService

BLEU_NUIT = "#17324D"
IVOIRE = "#F4F1EA"


class FenetreConnexion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HOTEL MANAGER - Connexion")
        self.geometry("380x340")
        self.resizable(False, False)
        self.configure(bg=IVOIRE)

        self.auth = AuthService()
        self.connecte = False

        tk.Label(self, text="HOTEL MANAGER", bg=BLEU_NUIT, fg="white",
                 font=("Segoe UI", 16, "bold"), pady=16).pack(fill="x")

        cadre = tk.Frame(self, bg=IVOIRE)
        cadre.pack(padx=32, pady=24, fill="x")

        tk.Label(cadre, text="Identifiant", bg=IVOIRE, anchor="w").pack(fill="x")
        self.login = ttk.Entry(cadre)
        self.login.pack(fill="x", pady=(0, 12))

        tk.Label(cadre, text="Mot de passe", bg=IVOIRE, anchor="w").pack(fill="x")
        self.mdp = ttk.Entry(cadre, show="•")
        self.mdp.pack(fill="x", pady=(0, 20))

        ttk.Button(cadre, text="Se connecter", command=self.se_connecter).pack(fill="x")

        self.login.focus()
        self.bind("<Return>", lambda e: self.se_connecter())

    def se_connecter(self):
        try:
            utilisateur = self.auth.authentifier(self.login.get(), self.mdp.get())
        except ValueError as erreur:
            messagebox.showerror("Connexion refusée", str(erreur), parent=self)
            self.mdp.delete(0, "end")
            self.mdp.focus()
            return

        session.utilisateur.update(utilisateur)
        self.connecte = True
        self.destroy()