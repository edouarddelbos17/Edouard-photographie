# Edouard - Photographie

Le site d'Edouard Delbos, refait à partir de son site Pixieset : même apparence, mais en
fichiers simples qu'on peut héberger gratuitement, sans limite de photos.

Tout est en HTML, CSS et JavaScript « à la main », sans framework (grosse boîte à outils
comme React). Un seul script Python assemble les pages.

## Voir le site sur son ordinateur

```bash
python3 construire.py --servir
```

Puis ouvrir <http://localhost:8000>. Après une modification, relancer la commande.

## Comment c'est rangé

| Dossier / fichier | Rôle |
|---|---|
| `src/pages/` | Le contenu de chaque page. Le chemin du fichier donne l'adresse : `src/pages/galerie/paysage/espagne.html` → `/galerie/paysage/espagne/` |
| `src/gabarit.html` | L'en-tête, le menu et le pied de page, communs à toutes les pages |
| `src/css/site.css` | Toute l'apparence (couleurs, polices, grille) |
| `src/js/site.js` | Les comportements (menu, diaporamas, photo en grand, formulaire) |
| `src/photos/` | Les photos, un dossier par galerie + `pages/` pour les photos isolées |
| `src/polices/` | Les polices Archivo et Roboto Mono, hébergées sur le site |
| `construire.py` | Assemble le tout dans `site/` |
| `outils/remplacer_photos.py` | Fabrique les versions web à partir des gros originaux |
| `POUR_EDOUARD.md` | La liste de ce qu'Edouard doit faire de son côté (à lui envoyer) |
| `site/` | Le résultat, fabriqué automatiquement. **Ne jamais le modifier à la main** |

## Modifier un texte

Ouvrir le fichier de la page dans `src/pages/`, changer le texte, relancer `construire.py`.

Les textes d'Edouard ont été mis en place le 1er décembre 2026 (Accueil, Portrait,
Automobile, Concert, Contact ; partie « Areas of work » retirée de la page À propos).
Textes d'exemple du modèle Pixieset **encore en place** :

- Paysage : la petite ligne « Featured love stories »
- Sports : la petite ligne « Explore my work »
- Porsche, McLaren, Ferrari et Lamborghini : paragraphe « This is a paragraph… »

Typographie : mettre une espace insécable (caractère U+00A0) avant `! ? : ;`, comme en
français imprimé, pour que la ponctuation ne passe jamais seule à la ligne.

## Ajouter, retirer ou réordonner des photos

Chaque galerie lit un dossier de `src/photos/` :

1. déposer la photo (JPEG, 2000 px de grand côté environ) dans le dossier ;
2. l'ordre d'affichage est celui de `ordre.txt` (un nom de fichier par ligne). Une photo
   absente de `ordre.txt` s'affiche à la fin ;
3. relancer `python3 construire.py`.

Pour partir des gros originaux d'Edouard sans les redimensionner à la main :

```bash
python3 outils/remplacer_photos.py "/chemin/du/dossier/ou/archive.zip"
```

Le script retrouve chaque photo du site par son nom et la remplace par une version légère.
Les originaux ne sont jamais modifiés ni copiés dans le projet.

## Comprendre le placement des éléments

Chaque page est une pile de **blocs**. Un bloc contient une **grille** invisible de
24 colonnes (8 sur téléphone), comme du papier quadrillé. Chaque élément dit quelles cases
il occupe :

```html
<div class="el texte v-bas" style="--d:5/2/span 8/span 12; --t:14/2/span 10/span 24; --m:1/2/span 12/span 8">
```

- `--d` = ordinateur, `--t` = tablette, `--m` = téléphone
- la valeur se lit : **ligne de départ / colonne de départ / hauteur / largeur**
- la colonne 1 et la dernière sont les marges de la page : le contenu commence colonne 2

Classes utiles : `v-haut` `v-centre` `v-bas` (alignement vertical), `centre` `droite`
`justifie` (texte), `blanc` (texte sur une photo), `t-banniere` `t-surtitre` `t-grand`
(tailles de texte).

Types de galeries :

```html
<div class="diaporama" data-photos="dossier"></div>            <!-- une photo à la fois -->
<div class="diaporama cotes" data-photos="dossier"></div>      <!-- flèches sur les côtés -->
<div class="diaporama compteur" data-photos="dossier"></div>   <!-- avec « 1 / 3 » -->
<div class="diaporama vignettes" data-photos="dossier"></div>  <!-- avec bande de miniatures -->
<div class="carrousel" data-photos="dossier"></div>            <!-- photos côte à côte -->
<div class="mosaique" data-photos="dossier"></div>             <!-- rangées de photos -->
<div class="mosaique colonnes" data-photos="dossier"></div>    <!-- 3 colonnes -->
```

## Mise en ligne

Tous les comptes sont **au nom d'Edouard** ; Carlos y est invité comme collaborateur.

1. **GitHub** (stocke le code). Edouard crée un compte et un dépôt vide `edouard-photographie`,
   puis invite Carlos (Settings → Collaborators). Carlos envoie le projet :
   ```bash
   git remote add origin https://github.com/COMPTE-EDOUARD/edouard-photographie.git
   git push -u origin main
   ```
2. **Netlify** (héberge le site). Edouard crée un compte sur <https://www.netlify.com> avec
   son compte GitHub → « Add new site » → « Import an existing project » → choisir le dépôt.
   Rien à régler : `netlify.toml` indique déjà la commande et le dossier. À chaque
   `git push`, le site se met à jour tout seul.
3. **Formulaire de contact.** Dans Netlify : Forms → « Enable form detection », redéployer,
   puis Forms → contact → Settings → Notifications → ajouter l'e-mail d'Edouard.
   Gratuit jusqu'à 100 messages par mois. Le formulaire ne marche pas en local : c'est normal.
4. **Nom de domaine** (environ 10 € par an, chez OVH ou Gandi par exemple, au nom d'Edouard).
   Dans Netlify : Domain management → « Add a domain » et suivre les instructions.
   Le certificat HTTPS (le cadenas) est créé automatiquement.

## Mentions légales et données personnelles

La page `src/pages/mentions-legales.html` est rédigée pour un portfolio **personnel, non
professionnel** : nom de l'éditeur, hébergeur, droit d'auteur, droit à l'image, RGPD.
L'e-mail et le téléphone d'Edouard sont affichés sur la page Contact, à sa demande.

- Si Edouard facture des prestations, il faut y ajouter son adresse, son téléphone et son SIRET.
- Le site ne dépose aucun cookie et n'appelle aucun service extérieur : pas besoin de bandeau
  de consentement. Ajouter le widget Curator (ou des statistiques) changerait cela : il
  faudrait alors le mentionner dans cette page.
- Ce texte suit les modèles courants, il n'a pas été relu par un juriste.

## Formats d'écran

Trois mises en page, choisies selon la largeur de l'écran :

| Largeur | Format | Grille | Menu |
|---|---|---|---|
| 992 px et plus | ordinateur (`--d`) | 24 colonnes | liens en ligne |
| 768 à 991 px | tablette (`--t`) | 24 colonnes | burger |
| 767 px et moins | téléphone (`--m`) | 8 colonnes | burger |

## Référencement

Chaque page a son titre, sa description et son adresse canonique. À la mise en ligne,
Netlify fournit l'adresse du site et `construire.py` fabrique alors `sitemap.xml` (le plan
du site pour Google). En local ce fichier n'existe pas, c'est normal.

## Instagram

La page « Réseaux sociaux » affiche 14 photos fixes rangées dans `src/photos/instagram/`.
Pour les rafraîchir : remplacer les fichiers, garder `ordre.txt` à jour, reconstruire.

Pour un flux qui se met à jour tout seul (comme sur Pixieset) : Edouard crée un compte
gratuit sur <https://curator.io>, connecte son Instagram (compte professionnel requis) et
crée un flux. Curator donne alors un petit code à coller dans
`src/pages/reseaux-sociaux.html`, à la place de la ligne `<div class="grille-insta" …>`.
Points à vérifier à ce moment-là : que 14 publications s'affichent, et la taille de la
mention « Powered by Curator ».

## Ce qui a été corrigé par rapport au site Pixieset

- Adresses lisibles (`/galerie/concert/` au lieu de `/gallery-4`)
- Liens morts réparés : bouton « View gallery » qui menait à une page inexistante, bouton
  « Button » sans destination, lien `@e4delb7` vide, dernière flèche de l'accueil
- Page Galerie : les liens qui se chevauchaient sur tablette et téléphone sont remis en ordre
- Grands vides en bas des pages Paysage et Sports sur téléphone supprimés
- Page Rugby : titre et bouton Retour ajoutés ; page Football (vide) : message « Photos à venir »
- Bouton « Retour » ajouté sur Jeanne, Studio, Espagne et Narbonne
- Formulaire : libellés en français, case « Option A / Option B » remplacée par l'accord RGPD
- Fautes : « Réalisé » (au lieu de « Réaliser », « Réalsier »), « Retourner à l'accueil »
- Ajouts : mentions légales, page 404, icône du site, textes alternatifs des images
