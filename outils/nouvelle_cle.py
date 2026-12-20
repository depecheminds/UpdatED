"""Crée la paire de clés d'UpdatED (à faire une seule fois).

    python3 outils/nouvelle_cle.py /chemin/hors/du/depot/updated.cle

Écrit la clé secrète dans le fichier donné (à garder précieusement, hors de tout dépôt)
et la clé publique dans cles/updated.pub (publique, à copier dans chaque application).
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
import updated  # noqa: E402

if len(sys.argv) != 2:
    sys.exit(__doc__)
cible = sys.argv[1]
if os.path.exists(cible):
    sys.exit("%s existe déjà : on ne remplace jamais une clé." % cible)
if os.path.abspath(cible).startswith(RACINE + os.sep):
    sys.exit("La clé secrète ne doit pas être dans le dépôt.")
secret = os.urandom(32)
with open(cible, "w") as f:
    f.write(secret.hex() + "\n")
os.chmod(cible, 0o600)
os.makedirs(os.path.join(RACINE, "cles"), exist_ok=True)
with open(os.path.join(RACINE, "cles", "updated.pub"), "w") as f:
    f.write(updated.cle_publique(secret).hex() + "\n")
print("Clé publique :", updated.cle_publique(secret).hex())
