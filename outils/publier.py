"""Publie une nouvelle version d'une application dans UpdatED (dépôt public des versions).

    python3 outils/publier.py bloaded 0.8.0 ../bloaded-0.8.0.zip --cle /chemin/updated.cle \
        --notes-fr "Interface en anglais…" --notes-en "English interface…"

Copie le zip dans <appli>/, écrit <appli>/manifeste.json et sa signature <appli>/manifeste.sig.
Il reste à faire « git add, commit, push ». La clé secrète ne doit JAMAIS être mise dans un dépôt.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
import updated  # noqa: E402


NOMS = {"bloaded": "BloadED", "zoomflopped": "ZoomFloppED", "greased": "GreasED"}
DEBUT, FIN = "<!-- telechargements -->", "<!-- /telechargements -->"


def table_telechargements():
    """Le tableau « Télécharger » du README : la dernière version de chaque application."""
    lignes = ["| Application | Version | Date | Télécharger | SHA-256 |", "|---|---|---|---|---|"]
    for app in sorted(os.listdir(RACINE)):
        f = os.path.join(RACINE, app, "manifeste.json")
        if not os.path.isfile(f):
            continue
        m = json.load(open(f, encoding="utf-8"))
        lien = "https://github.com/%s/raw/%s/%s/%s" % (updated.DEPOT, updated.BRANCHE, app, m["fichier"])
        lignes.append("| **%s** | %s | %s | [%s](%s) | `%s…` |" % (NOMS.get(app, app), m["version"], m.get("date", ""),
                                                                   m["fichier"], lien, m["sha256"][:16]))
    return "\n".join(lignes)


def maj_readme():
    p = os.path.join(RACINE, "README.md")
    s = open(p, encoding="utf-8").read()
    if DEBUT in s and FIN in s:
        avant, reste = s.split(DEBUT, 1)
        s = avant + DEBUT + "\n" + table_telechargements() + "\n" + FIN + reste.split(FIN, 1)[1]
        open(p, "w", encoding="utf-8").write(s)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("app")
    p.add_argument("version")
    p.add_argument("zip")
    p.add_argument("--cle", required=True, help="fichier de la clé secrète (64 caractères hexadécimaux)")
    p.add_argument("--notes-fr", default="")
    p.add_argument("--notes-en", default="")
    a = p.parse_args()
    secret = bytes.fromhex(open(a.cle).read().split()[0])
    publique = open(os.path.join(RACINE, "cles", "updated.pub")).read().split()[0]
    if updated.cle_publique(secret).hex() != publique:
        sys.exit("Cette clé secrète ne correspond pas à cles/updated.pub.")
    dossier = os.path.join(RACINE, a.app)
    os.makedirs(dossier, exist_ok=True)
    nom = "%s-%s.zip" % (a.app, a.version)
    for vieux in os.listdir(dossier):                  # une seule version gardée : le dépôt reste léger
        if vieux.endswith(".zip") and vieux != nom:
            os.remove(os.path.join(dossier, vieux))
    shutil.copyfile(a.zip, os.path.join(dossier, nom))
    donnees = open(a.zip, "rb").read()
    m = {"app": a.app, "version": a.version, "date": time.strftime("%Y-%m-%d"), "fichier": nom,
         "taille": len(donnees), "sha256": hashlib.sha256(donnees).hexdigest(),
         "notes": {"fr": a.notes_fr, "en": a.notes_en}}
    brut = json.dumps(m, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"
    open(os.path.join(dossier, "manifeste.json"), "wb").write(brut)
    open(os.path.join(dossier, "manifeste.sig"), "w").write(updated.signer(secret, brut).hex() + "\n")
    assert updated.verifier_signature(bytes.fromhex(publique), brut, bytes.fromhex(open(os.path.join(dossier, "manifeste.sig")).read().strip()))
    maj_readme()
    print("%s %s publié dans %s (signé, %d octets)" % (a.app, a.version, dossier, len(donnees)))


if __name__ == "__main__":
    main()
