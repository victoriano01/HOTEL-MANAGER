import hashlib
import hmac
import os

def hasher_mot_de_passe(mot_de_passe):
    sel = os.urandom(16)
    empreinte = hashlib.pbkdf2_hmac("sha256",mot_de_passe.encode("utf-8"),sel,200_000)
    return sel.hex() + "$" + empreinte.hex()

def verifier_mot_de_passe(mot_de_passe, stocke):
    sel_hex, empreinte_hex = stocke.split("$")
    sel = bytes.fromhex(sel_hex)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"), sel, 200_000)
    return hmac.compare_digest(empreinte.hex(), empreinte_hex)
