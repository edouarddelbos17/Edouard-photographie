#!/usr/bin/env python3
"""Construit le site : assemble les pages de src/ et écrit le résultat dans site/.

Utilisation :
    python3 construire.py            construit le site dans site/
    python3 construire.py --servir   construit, puis sert le site sur http://localhost:8000
    python3 construire.py --servir 8080   idem, sur un autre port

Pourquoi un script ? Toutes les pages partagent le même en-tête et le même pied de page.
Plutôt que de les recopier dans 20 fichiers, on les écrit une seule fois dans
src/gabarit.html, et ce script les colle autour de chaque page. Il remplit aussi les
galeries à partir des dossiers de photos : pour ajouter une photo, on la dépose dans
le bon dossier et on relance le script.

Aucune dépendance : seulement la bibliothèque standard de Python.
"""

import datetime
import functools
import html
import http.server
import os
import re
import shutil
import struct
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
SRC = RACINE / "src"
PAGES = SRC / "pages"
PHOTOS = SRC / "photos"
SORTIE = RACINE / "site"
NOM_SITE = "Edouard - Photographie"
EXTENSIONS_PHOTO = {".jpg", ".jpeg", ".png", ".webp"}
# Adresse publique du site. Netlify la fournit tout seul pendant la mise en ligne (variable URL) ;
# sur ton ordinateur elle est vide, et le plan du site n'est simplement pas fabriqué.
ADRESSE_SITE = os.environ.get("URL", "").rstrip("/")


# --------------------------------------------------------------------------
# Photos
# --------------------------------------------------------------------------

def taille_image(chemin: Path):
    """Renvoie (largeur, hauteur) d'une image en lisant seulement son en-tête.

    Le navigateur a besoin des dimensions avant d'avoir chargé la photo, sinon la
    page « saute » quand l'image arrive.
    """
    with open(chemin, "rb") as f:
        debut = f.read(32)
        if debut[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", debut[16:24])
        if debut[:2] == b"\xff\xd8":  # JPEG : on avance de segment en segment jusqu'à celui des dimensions
            f.seek(2)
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
                longueur = struct.unpack(">H", f.read(2))[0]
                if 0xC0 <= marqueur <= 0xCF and marqueur not in (0xC4, 0xC8, 0xCC):
                    f.read(1)
                    hauteur, largeur = struct.unpack(">HH", f.read(4))
                    return largeur, hauteur
                f.seek(longueur - 2, 1)
    return 3, 2  # valeur de secours si le format n'est pas reconnu


def photos_du_dossier(nom: str):
    """Liste les photos d'un dossier de src/photos/, dans l'ordre d'affichage.

    L'ordre vient du fichier ordre.txt (un nom de fichier par ligne). Les photos
    absentes de ordre.txt sont ajoutées à la fin, par ordre alphabétique : il
    suffit donc de déposer une photo dans le dossier pour qu'elle apparaisse.
    """
    dossier = PHOTOS / nom
    if not dossier.is_dir():
        print(f"  ⚠ dossier de photos introuvable : src/photos/{nom}")
        return []
    presentes = {p.name: p for p in dossier.iterdir() if p.suffix.lower() in EXTENSIONS_PHOTO}
    ordre = []
    fichier_ordre = dossier / "ordre.txt"
    if fichier_ordre.exists():
        for ligne in fichier_ordre.read_text(encoding="utf-8").splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            if ligne in presentes:
                ordre.append(ligne)
            else:
                print(f"  ⚠ {nom}/ordre.txt cite « {ligne} », absent du dossier")
    ordre += sorted(n for n in presentes if n not in ordre)
    resultat = []
    for n in ordre:
        largeur, hauteur = taille_image(presentes[n])
        resultat.append({"url": f"/photos/{nom}/{n}", "l": largeur, "h": hauteur})
    return resultat


# --------------------------------------------------------------------------
# Galeries : diaporama, carrousel, mosaïque, grille Instagram
# --------------------------------------------------------------------------

def html_diaporama(classes: str, photos, alt: str) -> str:
    diapos = []
    for i, p in enumerate(photos):
        # Seule la première photo est chargée d'emblée ; les autres attendent (data-src).
        source = f'src="{p["url"]}"' if i == 0 else f'data-src="{p["url"]}"'
        diapos.append(f'<figure class="diapo"><img {source} width="{p["l"]}" height="{p["h"]}" alt="{alt} — photo {i + 1}"></figure>')
    fleches = ('<button class="fleche prec" aria-label="Photo précédente"></button>'
               '<button class="fleche suiv" aria-label="Photo suivante"></button>')
    compteur = '<div class="diapo-compteur" aria-live="polite"></div>'
    scene = '<div class="diapo-scene">' + "".join(diapos)
    if "vignettes" in classes:
        vignettes = "".join(
            f'<button aria-label="Voir la photo {i + 1}"><img src="{p["url"]}" width="{p["l"]}" height="{p["h"]}" loading="lazy" alt=""></button>'
            for i, p in enumerate(photos))
        return (f'<div class="diaporama{classes}">{scene}</div>'
                f'<div class="diapo-vignettes">{vignettes}</div>'
                f'<div class="diapo-barre">{fleches}{compteur}</div></div>')
    if "cotes" in classes:  # flèches en dehors de la photo
        return f'<div class="diaporama{classes}">{scene}</div>{fleches}</div>'
    extra = compteur if "compteur" in classes else ""
    return f'<div class="diaporama{classes}">{scene}{fleches}{extra}</div></div>'


def html_carrousel(classes: str, photos, alt: str) -> str:
    figures = "".join(
        f'<figure><img src="{p["url"]}" width="{p["l"]}" height="{p["h"]}" loading="lazy" alt="{alt} — photo {i + 1}"></figure>'
        for i, p in enumerate(photos))
    return (f'<div class="carrousel{classes}"><div class="carrousel-piste">{figures}</div>'
            '<button class="fleche prec" aria-label="Photos précédentes"></button>'
            '<button class="fleche suiv" aria-label="Photos suivantes"></button></div>')


def html_mosaique(classes: str, photos, alt: str) -> str:
    figures = "".join(
        f'<figure style="aspect-ratio:{p["l"]}/{p["h"]}"><img src="{p["url"]}" width="{p["l"]}" height="{p["h"]}" loading="lazy" alt="{alt} — photo {i + 1}"></figure>'
        for i, p in enumerate(photos))
    return f'<div class="mosaique{classes}">{figures}</div>'


def html_insta(classes: str, photos, alt: str, lien: str) -> str:
    cases = "".join(
        f'<a href="{lien}" target="_blank" rel="noopener" aria-label="Voir sur Instagram (photo {i + 1})">'
        f'<img src="{p["url"]}" width="{p["l"]}" height="{p["h"]}" loading="lazy" alt=""></a>'
        for i, p in enumerate(photos))
    return f'<div class="grille-insta{classes}">{cases}</div>'


MOTIF_GALERIE = re.compile(
    r'<div class="(diaporama|carrousel|mosaique|grille-insta)([^"]*)" data-photos="([^"]+)"([^>]*)></div>')


def remplir_galeries(contenu: str, titre: str) -> str:
    def remplace(m):
        genre, classes, dossier, reste = m.groups()
        photos = photos_du_dossier(dossier)
        alt = html.escape(titre, quote=True)
        if genre == "diaporama":
            return html_diaporama(classes, photos, alt)
        if genre == "carrousel":
            return html_carrousel(classes, photos, alt)
        if genre == "mosaique":
            return html_mosaique(classes, photos, alt)
        lien = re.search(r'data-lien="([^"]+)"', reste)
        return html_insta(classes, photos, alt, lien.group(1) if lien else "#")
    return MOTIF_GALERIE.sub(remplace, contenu)


# --------------------------------------------------------------------------
# Grille sur téléphone
# --------------------------------------------------------------------------

MOTIF_BLOC = re.compile(r'(<section class="bloc[^"]*"[^>]*?style=")([^"]*)(".*?</section>)', re.S)
MOTIF_ELEMENT = re.compile(r'class="el ([^"]*)"[^>]*?style="([^"]*)"')


def rangees_telephone(contenu: str) -> str:
    """Calcule, pour chaque bloc, la hauteur des lignes de la grille sur téléphone.

    Sur un petit écran le texte passe à la ligne et prend plus de place. Les lignes
    qui portent du texte deviennent donc basses et extensibles (T) ; les autres
    gardent la hauteur normale (R). Le résultat est écrit dans --rangees-m.
    """
    def traite(m):
        debut, style, suite = m.groups()
        nb = re.search(r"--lignes-m:\s*(\d+)", style)
        if not nb or "--rangees-m" in style:
            return m.group(0)
        nb = int(nb.group(1))
        texte = [False] * nb
        for classes, style_el in MOTIF_ELEMENT.findall(suite):
            if "texte" not in classes.split():
                continue
            place = re.search(r"--m:\s*(\d+)\s*/\s*\d+\s*/\s*span\s*(\d+)", style_el)
            if place:
                depart, hauteur = int(place.group(1)), int(place.group(2))
                for ligne in range(depart - 1, min(depart - 1 + hauteur, nb)):
                    texte[ligne] = True
        morceaux, i = [], 0
        while i < nb:  # regroupe les lignes voisines du même type
            j = i
            while j < nb and texte[j] == texte[i]:
                j += 1
            morceaux.append(f"repeat({j - i},var(--{'T' if texte[i] else 'R'}))")
            i = j
        return f"{debut}{style};--rangees-m:{' '.join(morceaux)}{suite}"
    return MOTIF_BLOC.sub(traite, contenu)


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------

def lire_page(chemin: Path):
    """Sépare l'en-tête d'informations (le commentaire du début) du contenu."""
    texte = chemin.read_text(encoding="utf-8")
    infos = {}
    m = re.match(r"\s*<!--(.*?)-->", texte, re.S)
    if m:
        for ligne in m.group(1).splitlines():
            if ":" in ligne:
                cle, valeur = ligne.split(":", 1)
                infos[cle.strip()] = valeur.strip()
        texte = texte[m.end():]
    return infos, texte.strip("\n")


def adresse_de(chemin: Path) -> str:
    """src/pages/galerie/paysage/espagne.html  →  /galerie/paysage/espagne/"""
    relatif = chemin.relative_to(PAGES).with_suffix("")
    morceaux = [p for p in relatif.parts if p != "index"]
    return "/" + "/".join(morceaux) + ("/" if morceaux else "")


def construire():
    gabarit = (SRC / "gabarit.html").read_text(encoding="utf-8")
    gabarit = re.sub(r"<!-- GABARIT.*?-->\n", "", gabarit, count=1, flags=re.S)
    version = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    annee = str(datetime.date.today().year)

    if SORTIE.exists():  # on repart de zéro, sauf pour les photos (longues à recopier)
        for element in SORTIE.iterdir():
            if element.name == "photos":
                continue
            shutil.rmtree(element) if element.is_dir() else element.unlink()
    SORTIE.mkdir(exist_ok=True)

    nb = 0
    adresses = []
    for chemin in sorted(PAGES.rglob("*.html")):
        infos, contenu = lire_page(chemin)
        adresse = adresse_de(chemin)
        titre = infos.get("titre", "")
        contenu = remplir_galeries(contenu, titre or NOM_SITE)
        contenu = rangees_telephone(contenu)
        page = gabarit
        remplacements = {
            "titre_complet": html.escape(f"{titre} - {NOM_SITE}" if titre else NOM_SITE),
            "description": html.escape(infos.get("description", "Edouard Delbos, photographe : portrait, paysage, automobile, concert et sport."), quote=True),
            "entete": infos.get("entete", ""),
            "version": version,
            "annee": annee,
            "contenu": contenu,
            "adresse_complete": ADRESSE_SITE + adresse,
            "racine": ADRESSE_SITE,
        }
        for cle, valeur in remplacements.items():
            page = page.replace("{{" + cle + "}}", valeur)
        # Signale la page courante dans le menu (utile aux lecteurs d'écran et au style).
        page = page.replace(f'<a href="{adresse}">', f'<a href="{adresse}" aria-current="page">')

        if chemin.name == "404.html" and chemin.parent == PAGES:
            cible = SORTIE / "404.html"
            page = page.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"')
        else:
            adresses.append(adresse)
            cible = SORTIE / adresse.strip("/") / "index.html"
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(page, encoding="utf-8")
        nb += 1

    for dossier in ("css", "js", "polices"):
        shutil.copytree(SRC / dossier, SORTIE / dossier)
    copier_photos()
    for fichier in SRC.glob("*.*"):  # robots.txt, favicon… posés à la racine de src/
        if fichier.name != "gabarit.html":
            shutil.copy2(fichier, SORTIE / fichier.name)
    if ADRESSE_SITE:  # plan du site pour les moteurs de recherche
        lignes = "".join(f"  <url><loc>{ADRESSE_SITE}{a}</loc></url>\n" for a in adresses)
        (SORTIE / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + lignes + "</urlset>\n", encoding="utf-8")
        with open(SORTIE / "robots.txt", "a", encoding="utf-8") as f:
            f.write(f"Sitemap: {ADRESSE_SITE}/sitemap.xml\n")
    print(f"✔ {nb} pages construites dans {SORTIE.relative_to(RACINE)}/")


def copier_photos():
    """Copie les photos vers site/photos en ne recopiant que ce qui a changé."""
    vues = set()
    for source in PHOTOS.rglob("*"):
        if source.is_dir() or source.suffix.lower() not in EXTENSIONS_PHOTO:
            continue
        cible = SORTIE / "photos" / source.relative_to(PHOTOS)
        vues.add(cible)
        if (not cible.exists() or cible.stat().st_size != source.stat().st_size
                or cible.stat().st_mtime < source.stat().st_mtime):
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, cible)
    racine_photos = SORTIE / "photos"
    if racine_photos.exists():  # retire du site les photos supprimées de src/
        for cible in racine_photos.rglob("*"):
            if cible.is_file() and cible not in vues:
                cible.unlink()


def servir(port: int = 8000):
    gestionnaire = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SORTIE))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), gestionnaire) as serveur:
        print(f"Site visible sur http://localhost:{port}  (Ctrl+C pour arrêter)")
        try:
            serveur.serve_forever()
        except KeyboardInterrupt:
            print("\nServeur arrêté.")


if __name__ == "__main__":
    construire()
    if "--servir" in sys.argv:
        suite = sys.argv[sys.argv.index("--servir") + 1:]
        servir(int(suite[0]) if suite and suite[0].isdigit() else 8000)
