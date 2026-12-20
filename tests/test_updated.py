"""Tests d'UpdatED : signature, refus des fichiers modifiés, installation sûre.

    python3 tests/test_updated.py
"""
import hashlib
import io
import json
import os
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import updated  # noqa: E402
from updated import UpdatED, ErreurMaj  # noqa: E402

SECRET = bytes(range(32))
PUB = updated.cle_publique(SECRET).hex()


def faire_zip(fichiers):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for n, d in fichiers.items():
            z.writestr(n, d)
    return b.getvalue()


def manifeste(app="appli", version="2.0", donnees=b"", **plus):
    m = {"app": app, "version": version, "fichier": "appli-%s.zip" % version, "taille": len(donnees),
         "sha256": hashlib.sha256(donnees).hexdigest()}
    m.update(plus)
    brut = json.dumps(m).encode()
    return brut, updated.signer(SECRET, brut).hex().encode()


def test_rfc8032():
    s = bytes.fromhex("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb")
    assert updated.cle_publique(s).hex() == "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
    assert updated.signer(s, bytes([0x72])).hex() == (
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
        "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00")


def test_manifeste_signe_accepte():
    u = UpdatED("appli", "1.0", PUB, tempfile.mkdtemp())
    m = u.lire_manifeste(*manifeste())
    assert m["version"] == "2.0"


def test_manifeste_modifie_refuse():
    u = UpdatED("appli", "1.0", PUB, tempfile.mkdtemp())
    brut, sig = manifeste()
    for falsifie in (brut.replace(b"2.0", b"9.0"), brut + b" "):
        try:
            u.lire_manifeste(falsifie, sig)
        except ErreurMaj as e:
            assert "Signature invalide" in str(e)
        else:
            raise AssertionError("manifeste modifié accepté")


def test_autre_cle_refusee():
    autre = updated.cle_publique(bytes(32)).hex()
    u = UpdatED("appli", "1.0", autre, tempfile.mkdtemp())
    try:
        u.lire_manifeste(*manifeste())
    except ErreurMaj:
        pass
    else:
        raise AssertionError("signature d'une autre clé acceptée")


def test_autre_appli_refusee():
    u = UpdatED("bloaded", "1.0", PUB, tempfile.mkdtemp())
    try:
        u.lire_manifeste(*manifeste(app="greased"))
    except ErreurMaj as e:
        assert "autre application" in str(e)
    else:
        raise AssertionError("manifeste d'une autre appli accepté")


def test_pas_de_retour_en_arriere():
    u = UpdatED("appli", "2.0", PUB, tempfile.mkdtemp())
    m = u.lire_manifeste(*manifeste(version="1.9"))
    try:
        u.installer(m)
    except ErreurMaj:
        pass
    else:
        raise AssertionError("version plus ancienne installée")


def test_http_refuse():
    try:
        updated._telecharger("http://exemple.org/x")
    except ErreurMaj as e:
        assert "HTTPS" in str(e)
    else:
        raise AssertionError("http accepté")


def test_zip_modifie_refuse():
    d = tempfile.mkdtemp()
    bon = faire_zip({"appli/a.txt": "neuf"})
    u = UpdatED("appli", "1.0", PUB, d)
    m = u.lire_manifeste(*manifeste(donnees=bon))
    mauvais = faire_zip({"appli/a.txt": "pirate"})
    updated._telecharger, vrai = (lambda url, *a, **k: mauvais), updated._telecharger
    try:
        u.installer(m)
    except ErreurMaj as e:
        assert "ne correspond pas" in str(e)
    else:
        raise AssertionError("zip modifié installé")
    finally:
        updated._telecharger = vrai
    assert not os.path.exists(os.path.join(d, "a.txt"))


def test_installation_et_copie_de_secours():
    d = tempfile.mkdtemp()
    open(os.path.join(d, "a.txt"), "w").write("vieux")
    os.makedirs(os.path.join(d, "python"))
    open(os.path.join(d, "python", "python.exe"), "w").write("garde")
    z = faire_zip({"appli/a.txt": "neuf", "appli/sous/b.txt": "b", "appli/python/python.exe": "remplace ?"})
    u = UpdatED("appli", "1.0", PUB, d)
    m = u.lire_manifeste(*manifeste(donnees=z))
    updated._telecharger, vrai = (lambda url, *a, **k: z), updated._telecharger
    try:
        faits = u.installer(m)
    finally:
        updated._telecharger = vrai
    assert sorted(faits) == ["a.txt", "sous/b.txt"], faits
    assert open(os.path.join(d, "a.txt")).read() == "neuf"
    assert open(os.path.join(d, "sous", "b.txt")).read() == "b"
    assert open(os.path.join(d, "python", "python.exe")).read() == "garde"
    assert open(os.path.join(d, ".ancienne-version", "a.txt")).read() == "vieux"
    assert not [n for n in os.listdir(d) if n.startswith(".maj-")]


def test_chemins_dangereux_refuses():
    for nom in ("appli/../../evade.txt", "/etc/evade"):
        d = tempfile.mkdtemp()
        u = UpdatED("appli", "1.0", PUB, d)
        try:
            u.installer_zip(faire_zip({nom: "x", "appli/ok.txt": "y"}))
        except ErreurMaj:
            pass
        else:
            raise AssertionError("chemin dangereux accepté : " + nom)
        assert not os.path.exists(os.path.join(d, "ok.txt"))


if __name__ == "__main__":
    n = 0
    for nom, f in sorted(globals().items()):
        if nom.startswith("test_"):
            f()
            n += 1
            print("OK  ", nom)
    print("%d test(s) réussi(s)" % n)
