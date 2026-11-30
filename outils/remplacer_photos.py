#!/usr/bin/env python3
"""Remplace les photos du site par des versions web tirées des originaux d'Edouard.

Utilisation :
    python3 outils/remplacer_photos.py "/chemin/vers/originaux"          dossier ou archive .zip
    python3 outils/remplacer_photos.py "/chemin/vers/originaux" --essai  montre ce qui serait fait, sans rien modifier

Ce que fait le script, pour chaque photo de src/photos/ :
  1. il cherche l'original qui porte le même nom (majuscules, espaces et tirets ignorés) ;
  2. il en fabrique une « version web » : redimensionnée et compressée, donc 10 à 20 fois
     plus légère, pour que le site se charge vite. L'original n'est jamais modifié ;
  3. il vérifie que la nouvelle image a les mêmes proportions que l'ancienne. Si ce n'est
     pas le cas (autre recadrage, mauvaise correspondance), il garde l'ancienne et le signale ;
  4. il retire les informations cachées dans le fichier (EXIF : position GPS, numéro de
     série de l'appareil…) qu'il vaut mieux ne pas publier.

Les originaux ne sont PAS copiés dans le projet : ils pèsent plusieurs Go.
Outil utilisé pour le redimensionnement : « sips », fourni avec macOS.
Après le script, relancer : python3 construire.py
"""

import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PHOTOS = RACINE / "src" / "photos"
FORMATS_SOURCE = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff"}  # pas les RAW (.cr3, .arw) : non retouchés
GRAND_COTE = {"pages": 2560}   # photos plein écran : plus grandes
GRAND_COTE_DEFAUT = 2000       # plus grand côté, en pixels, des autres photos
QUALITE = 80                   # compression JPEG (0 à 100) : 80 est un bon compromis poids / netteté
DOSSIERS_IGNORES = {"instagram"}


def cle(nom: str) -> str:
    """« _B3A2075 copie.JPG » et « _B3A2075copie.jpg » donnent la même clé."""
    return re.sub(r"[^a-z0-9]", "", Path(nom).stem.lower())


def dimensions_et_orientation(chemin: Path):
    """Lit largeur, hauteur et orientation EXIF d'un JPEG (orientation 1 = image à l'endroit)."""
    largeur = hauteur = None
    orientation = 1
    with open(chemin, "rb") as f:
        if f.read(2) != b"\xff\xd8":
            return None, None, 1
        while True:
            octet = f.read(1)
            while octet and octet != b"\xff":
                octet = f.read(1)
            while octet == b"\xff":
                octet = f.read(1)
            if not octet:
                break
            marqueur = octet[0]
            if marqueur in (0xD8, 0x01) or 0xD0 <= marqueur <= 0xD7:
                continue
            if marqueur == 0xDA:
                break
            longueur = struct.unpack(">H", f.read(2))[0]
            donnees = f.read(longueur - 2)
            if marqueur == 0xE1 and donnees[:6] == b"Exif\x00\x00":
                orientation = _orientation_exif(donnees[6:]) or 1
            elif 0xC0 <= marqueur <= 0xCF and marqueur not in (0xC4, 0xC8, 0xCC):
                hauteur, largeur = struct.unpack(">HH", donnees[1:5])
    return largeur, hauteur, orientation


def _orientation_exif(tiff: bytes):
    try:
        sens = "<" if tiff[:2] == b"II" else ">"
        debut = struct.unpack(sens + "I", tiff[4:8])[0]
        nb = struct.unpack(sens + "H", tiff[debut:debut + 2])[0]
        for i in range(nb):
            entree = tiff[debut + 2 + 12 * i: debut + 14 + 12 * i]
            if struct.unpack(sens + "H", entree[:2])[0] == 0x0112:
                return struct.unpack(sens + "H", entree[8:10])[0]
    except (struct.error, IndexError):
        pass
    return None


def retirer_exif(chemin: Path):
    """Réécrit le JPEG sans ses blocs EXIF / XMP (APP1) ni ses blocs propres aux logiciels (APP13)."""
    donnees = chemin.read_bytes()
    sortie = bytearray(donnees[:2])
    i = 2
    while i < len(donnees) - 4 and donnees[i] == 0xFF:
        marqueur = donnees[i + 1]
        if marqueur == 0xDA:   # début de l'image elle-même : on recopie tout le reste
            break
        longueur = struct.unpack(">H", donnees[i + 2:i + 4])[0]
        if marqueur not in (0xE1, 0xED):
            sortie += donnees[i:i + 2 + longueur]
        i += 2 + longueur
    sortie += donnees[i:]
    chemin.write_bytes(bytes(sortie))


def lister_originaux(source: Path):
    """Renvoie {clé: [(nom, taille, lecteur)]} ; « lecteur » copie l'original vers un chemin donné."""
    index = {}
    if source.is_dir():
        for p in source.rglob("*"):
            if p.is_file() and p.suffix.lower() in FORMATS_SOURCE and not p.name.startswith("."):
                index.setdefault(cle(p.name), []).append(
                    (str(p), p.stat().st_size, lambda cible, p=p: shutil.copyfile(p, cible)))
        return index, None
    archive = zipfile.ZipFile(source)
    for info in archive.infolist():
        nom = info.filename
        base = os.path.basename(nom)
        if nom.startswith("__MACOSX") or nom.endswith("/") or base.startswith("."):
            continue
        if Path(base).suffix.lower() not in FORMATS_SOURCE:
            continue

        def lecteur(cible, info=info):
            with archive.open(info) as entree, open(cible, "wb") as sortie:
                shutil.copyfileobj(entree, sortie)
        index.setdefault(cle(base), []).append((nom, info.file_size, lecteur))
    return index, archive


def main():
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    essai = "--essai" in sys.argv
    if not arguments:
        sys.exit(__doc__)
    source = Path(arguments[0]).expanduser()
    if not source.exists():
        sys.exit(f"Introuvable : {source}")
    if not shutil.which("sips"):
        sys.exit("L'outil « sips » est introuvable (il est fourni avec macOS).")

    originaux, _archive = lister_originaux(source)
    print(f"{sum(len(v) for v in originaux.values())} originaux trouvés dans {source}")

    remplacees, absentes, refusees = 0, [], []
    avant = apres = 0
    with tempfile.TemporaryDirectory() as tmp:
        for web in sorted(PHOTOS.rglob("*.jpg")):
            dossier = web.parent.name
            if dossier in DOSSIERS_IGNORES:
                continue
            candidats = originaux.get(cle(web.name))
            if not candidats:
                absentes.append(f"{dossier}/{web.name}")
                continue
            nom, _taille, lecteur = max(candidats, key=lambda c: c[1])   # le plus gros = la meilleure qualité
            if essai:
                print(f"  {dossier}/{web.name}  ←  {nom}")
                remplacees += 1
                continue
            brut = Path(tmp) / ("original" + Path(nom).suffix.lower())
            neuf = Path(tmp) / "web.jpg"
            lecteur(brut)
            cote = GRAND_COTE.get(dossier, GRAND_COTE_DEFAUT)
            resultat = subprocess.run(
                ["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(QUALITE), "-Z", str(cote),
                 str(brut), "--out", str(neuf)], capture_output=True, text=True)
            if resultat.returncode != 0 or not neuf.exists():
                refusees.append(f"{dossier}/{web.name} : conversion impossible")
                continue
            l0, h0, _ = dimensions_et_orientation(web)
            l1, h1, orientation = dimensions_et_orientation(neuf)
            if orientation in (5, 6, 7, 8):     # photo tournée de 90° par son EXIF
                l1, h1 = h1, l1
            if not (l0 and l1) or abs(l0 / h0 - l1 / h1) > 0.03 * (l0 / h0):
                refusees.append(f"{dossier}/{web.name} : proportions différentes ({l0}×{h0} sur le site, {l1}×{h1} pour l'original)")
                continue
            if orientation == 1:
                retirer_exif(neuf)
            avant += web.stat().st_size
            apres += neuf.stat().st_size
            shutil.copyfile(neuf, web)
            remplacees += 1
            if remplacees % 25 == 0:
                print(f"  … {remplacees} photos traitées")

    print(f"\n✔ {remplacees} photos {'à remplacer' if essai else 'remplacées'}")
    if not essai and remplacees:
        print(f"  poids de ces photos : {avant / 1e6:.0f} Mo avant, {apres / 1e6:.0f} Mo après")
    if absentes:
        print(f"\n⚠ {len(absentes)} photos sans original (elles gardent leur version actuelle) :")
        for a in absentes:
            print("   ", a)
    if refusees:
        print(f"\n⚠ {len(refusees)} photos laissées telles quelles :")
        for r in refusees:
            print("   ", r)
    if not essai:
        print("\nPense à relancer :  python3 construire.py")


if __name__ == "__main__":
    main()
