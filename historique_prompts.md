# Historique des prompts

Journal du projet : chaque demande, ce qui a été répondu, ce qui a changé et pourquoi.

**Dépôt GitHub** : https://github.com/edouarddelbos17/Edouard-photographie (public, au nom
d'Edouard, Carlos en collaborateur). Netlify et le nom de domaine seront aussi au nom d'Edouard.

---

## 1. Cadrage du projet (30/11/2026)

**Prompt** : « on va faire du retro engeniring […] je veu que tu le refasse en entier avec
chaque chose pareil […] il veut pas payer pro pour publier vu qu il a depasser 100 photos le
but serais de tout recuperer dans un code parce que c'est impossible de l exporter »
(via `/grill-me`, puis l'adresse du site Pixieset).

**Réponse** : six questions, une par une, puis un récapitulatif validé.

**Modifications** : aucune (cadrage seulement).

**Objectif** : fixer le périmètre avant de coder. Décisions : Carlos maintient le site ;
photos finales = originaux d'Edouard ; hébergement Netlify + nom de domaine ; même visuel
mais défauts corrigés ; tous les comptes au nom d'Edouard ; HTML/CSS/JS sans framework.

## 2. Flux Instagram (30/11/2026)

**Prompt** : capture de la page Réseaux sociaux, puis « c pas possible de faire un flux
aussi comme sur le site ? », « le widget fait des recherche pour que se sois le plus fidele
a notre cas tout en etant gratuit ».

**Réponse** : explication du jeton d'accès Instagram, comparaison de cinq widgets gratuits.
Choix validé : Curator.io gratuit, avec une grille fixe de 14 photos en solution de repli.

**Modifications** : aucune.

**Objectif** : garder une grille Instagram sans dépendre d'un abonnement.

## 3. Construction du site (30/11/2026)

**Prompt** : « go », puis « les photo sont entrain d etre telecharger dans le Lexar dossier
"site Edouard" » et « tout a ete telecharger correctement cette fois ci ».

**Réponse** : analyse des 21 pages du site Pixieset, construction du site complet, comparaison
des positions avec l'original, remplacement des photos par des versions web des originaux.

**Modifications** :
- création du projet : `construire.py`, `src/gabarit.html`, `src/css/site.css`, `src/js/site.js`
- 22 pages dans `src/pages/` (les 21 d'origine, les mentions légales, la page 404)
- `src/photos/` : 216 photos en 12 dossiers + 14 photos Instagram
- `src/polices/` : Archivo et Roboto Mono hébergées sur le site
- `outils/remplacer_photos.py`, `netlify.toml`, `.gitignore`, `README.md`

**Objectif** : obtenir un site identique à l'œil, publiable gratuitement, que Carlos peut lire
et modifier seul. La grille de placement reprend exactement celle de Pixieset (24 colonnes,
8 sur téléphone), d'où des positions identiques au pixel près sur ordinateur.

## 4. Tous les formats, volet légal, tâches d'Edouard (30/11/2026)

**Prompt** : « oui faut que se sois nickel dans tout les format ensuite tu me dis quoi faire
vraiment fait tout ce qui possible actuelement pour avancer comme les truc legal, juste laisse
le texte de model comme il sont, edouard doit faire quoi de sont coter aussi »

**Réponse** : audit automatique des 21 pages sur 13 tailles d'écran (de 320 à 1920 px), comparaison
de la tablette avec l'original, corrections, mentions légales finalisées, fiche pour Edouard.

**Modifications** :
- `site.css` : taille de base qui suit l'écran entre 768 et 1439 px (comme l'original) ; menu qui
  tient sur une ligne jusqu'à 992 px ; sous-menu Galerie qui ne dépasse plus du bord droit ;
  marges et en-tête de la tablette alignés sur l'original ; pied de page collé en bas des pages courtes
- `gabarit.html` : logo sur deux lignes fixes, adresse canonique et balises de partage
- `ferrari-lamborghini.html` : bouton Retour qui chevauchait le titre sur tablette
- `contact.html` : champ anti-robots masqué proprement
- `mentions-legales.html` : version complète sans passage à remplir (adresse de Netlify vérifiée
  sur netlify.com, droit à l'image, transfert des données aux États-Unis)
- `construire.py` : plan du site `sitemap.xml` fabriqué à la mise en ligne
- nouveau fichier `POUR_EDOUARD.md`

**Objectif** : un rendu propre sur tous les écrans et un site publiable sans attendre. Les textes
d'exemple du modèle restent en place, comme demandé.

## 5. Nom de domaine chez GoDaddy (30/11/2026)

**Prompt** : « poru le nom de domaine je peu aller su go daddy ? »

**Réponse** : oui, tout registraire est compatible avec Netlify. Points de vigilance chez GoDaddy :
prix de renouvellement (souvent plus élevé que le premier achat), options payantes proposées
au moment de l'achat, compte à ouvrir au nom d'Edouard.

**Modifications** : aucune.

**Objectif** : choisir où acheter le domaine sans mauvaise surprise sur le coût réel.

## 6. Choix du registraire pour edelbos.com (30/11/2026)

**Prompt** : « edelbos.com tu me conseil quel site »

**Réponse** : edelbos.com semble libre (recherche whois : « No match »). Comparaison des prix de
renouvellement d'un .com : Cloudflare et Porkbun au plus bas et stables, Namecheap et GoDaddy
plus chers au renouvellement. Recommandation : Porkbun, ou Cloudflare.

**Modifications** : aucune.

**Objectif** : acheter le domaine au meilleur prix réel sur plusieurs années, au nom d'Edouard.

## 7. Domaine pour un an seulement (30/11/2026)

**Prompt** : « il veut sur un an et il dis apres on voit »

**Réponse** : pour un an, le prix de la première année compte plus que le renouvellement, donc
Namecheap ou la promotion GoDaddy peuvent coûter quelques euros de moins que Porkbun. Points de
vigilance : comparer le total TTC au paiement, décliner les options, et prévoir la fin de l'année
(rappel dans l'agenda, le site reste joignable sur son adresse netlify.app si le domaine expire).

**Modifications** : aucune.

**Objectif** : acheter edelbos.com pour le moins cher possible sans risquer de perdre le nom par oubli.

## 8. Transférer le domaine pour payer moins cher (30/11/2026)

**Prompt** : « il peu pas ensuite transferer chez quelqun d autre pour payer le prix le plus bas »

**Réponse** : oui, c'est possible, mais un transfert coûte en général le prix d'une année de
renouvellement (il ajoute un an au domaine) et il est bloqué 60 jours après l'achat ou un
précédent transfert. Il n'y a donc pas de première année « bon marché » à répétition. Un seul
transfert la deuxième année, vers Porkbun ou Cloudflare, reste utile si le premier registraire
est cher au renouvellement.

**Modifications** : aucune.

**Objectif** : éviter qu'Edouard paie un renouvellement trop cher la deuxième année s'il garde le nom.

## 9. Et un .fr, est-ce moins cher ? (30/11/2026)

**Prompt** : « et si on prend un .fr ça descend ? »

**Réponse** : oui, un .fr coûte un peu moins cher qu'un .com sur plusieurs années, à condition
d'éviter Gandi (7,20 € la première année, puis 28,78 € au renouvellement). OVHcloud est le moins
cher sur trois ans d'après un comparatif (20,57 € HT). edelbos.fr semble libre. GoDaddy et
Namecheap : prix non lisibles (pages bloquées), Porkbun : pas de .fr listé.

**Modifications** : aucune.

**Objectif** : choisir l'extension et le registraire les moins chers sans piège de renouvellement.

## 10. Comparaison des registraires pour le domaine le moins cher (30/11/2026)

**Prompt** : « fait une comparaison pour avoir le nom de domaine le moins chere en evitant les piege »

**Réponse** : prix relevés sur les pages officielles le 30/11/2026. Le moins cher vérifié :
edelbos.fr chez BookMyName, 7,18 € TTC la première année puis 7,91 € TTC. Pièges : Gandi (.fr à
28,78 € au renouvellement), GoDaddy et Namecheap (.com à 20-23 $ au renouvellement, sans la promo
à 1 $ citée plus tôt), prix en dollars pour le .com, options au panier. Cloudflare ne vend pas
de .fr. Prix de l'OVH non lisible sur sa page.

**Modifications** : aucune.

**Objectif** : acheter le nom de domaine d'Edouard au coût réel le plus bas, sans surprise.

## 11. Mise sur le GitHub d'Edouard (30/11/2026)

**Prompt** : « j ai recu l invitation de edouard peu tu mettre sur son github maintenant le site »

**Réponse** : dépôt trouvé (`edouarddelbos17/Edouard-photographie`, public, vide, invitation déjà
acceptée). Vérifications avant envoi : aucun fichier sensible suivi, aucune position GPS dans les
230 photos, aucun fichier de plus de 1,5 Mo. Premier commit sur `main`, puis envoi.

**Modifications** : dépôt Git local relié au dépôt d'Edouard ; premier commit de tout le projet
(le dossier `site/`, fabriqué automatiquement, n'est pas envoyé : Netlify le reconstruit).

**Objectif** : que Netlify puisse se brancher sur le dépôt et mettre le site en ligne.
