/* ==========================================================================
   Edouard - Photographie — comportements du site
   --------------------------------------------------------------------------
   1. En-tête qui se resserre au défilement
   2. Menu (burger sur téléphone, sous-menu Galerie)
   3. Visionneuse (photo en grand)
   4. Diaporamas
   5. Carrousels
   6. Mosaïques et grille Instagram
   7. Formulaire de contact
   Aucun outil externe : tout est écrit en JavaScript simple.
   ========================================================================== */

(function () {
  'use strict';

  /* 1. EN-TÊTE ------------------------------------------------------------- */
  const entete = document.querySelector('.entete');
  function majEntete() {
    entete.classList.toggle('colle', window.scrollY > 4);
  }
  if (entete) {
    majEntete();
    // « passive » promet au navigateur qu'on ne bloquera pas le défilement : il reste fluide.
    window.addEventListener('scroll', majEntete, { passive: true });
  }

  /* 2. MENU ---------------------------------------------------------------- */
  const burger = document.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', function () {
      const ouvert = document.documentElement.classList.toggle('menu-ouvert');
      burger.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
  }
  document.querySelectorAll('.plus').forEach(function (bouton) {
    bouton.addEventListener('click', function () {
      const item = bouton.closest('.a-sous-menu');
      const ouvert = item.classList.toggle('ouvert');
      bouton.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      document.documentElement.classList.remove('menu-ouvert');
      if (burger) burger.setAttribute('aria-expanded', 'false');
    }
  });

  /* 3. VISIONNEUSE --------------------------------------------------------- */
  // Une seule visionneuse pour toute la page ; on lui passe une liste de photos.
  const visio = { el: null, img: null, compte: null, liste: [], i: 0 };

  function creerVisionneuse() {
    const el = document.createElement('div');
    el.className = 'visionneuse';
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-label', 'Photo en grand');
    el.innerHTML =
      '<span class="compte"></span>' +
      '<button class="fermer" aria-label="Fermer">×</button>' +
      '<button class="fleche prec" aria-label="Photo précédente"></button>' +
      '<img alt="">' +
      '<button class="fleche suiv" aria-label="Photo suivante"></button>';
    document.body.appendChild(el);
    visio.el = el;
    visio.img = el.querySelector('img');
    visio.compte = el.querySelector('.compte');
    el.querySelector('.fermer').addEventListener('click', fermerVisionneuse);
    el.querySelector('.prec').addEventListener('click', function () { allerVisionneuse(-1); });
    el.querySelector('.suiv').addEventListener('click', function () { allerVisionneuse(1); });
    el.addEventListener('click', function (e) { if (e.target === el) fermerVisionneuse(); });
    surGlissement(el, function (sens) { allerVisionneuse(sens); });
  }
  function afficherVisionneuse() {
    visio.img.src = visio.liste[visio.i];
    visio.compte.textContent = (visio.i + 1) + ' / ' + visio.liste.length;
  }
  function ouvrirVisionneuse(liste, index) {
    if (!visio.el) creerVisionneuse();
    visio.liste = liste;
    visio.i = index;
    afficherVisionneuse();
    visio.el.classList.add('ouverte');
    document.documentElement.style.overflow = 'hidden';
    visio.el.querySelector('.fermer').focus();
  }
  function fermerVisionneuse() {
    visio.el.classList.remove('ouverte');
    document.documentElement.style.overflow = '';
  }
  function allerVisionneuse(sens) {
    const n = visio.liste.length;
    visio.i = (visio.i + sens + n) % n;   // le « % n » fait boucler : après la dernière, la première
    afficherVisionneuse();
  }
  document.addEventListener('keydown', function (e) {
    if (!visio.el || !visio.el.classList.contains('ouverte')) return;
    if (e.key === 'Escape') fermerVisionneuse();
    if (e.key === 'ArrowLeft') allerVisionneuse(-1);
    if (e.key === 'ArrowRight') allerVisionneuse(1);
  });

  // Détecte un glissement du doigt vers la gauche (+1) ou la droite (-1).
  function surGlissement(el, action) {
    let x0 = null, y0 = null;
    el.addEventListener('touchstart', function (e) {
      x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
    }, { passive: true });
    el.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      const dy = e.changedTouches[0].clientY - y0;
      x0 = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) action(dx < 0 ? 1 : -1);
    }, { passive: true });
  }

  // L'adresse réelle d'une image : « src », ou « data-src » si elle n'est pas encore chargée.
  function adresse(img) { return img.getAttribute('data-src') || img.getAttribute('src'); }
  function charger(img) {
    if (img && img.hasAttribute('data-src')) {
      img.src = img.getAttribute('data-src');
      img.removeAttribute('data-src');
    }
  }

  /* 4. DIAPORAMAS ---------------------------------------------------------- */
  document.querySelectorAll('.diaporama').forEach(function (racine) {
    const diapos = Array.prototype.slice.call(racine.querySelectorAll('.diapo'));
    const n = diapos.length;
    if (!n) return;
    const compteur = racine.querySelector('.diapo-compteur');
    const vignettes = Array.prototype.slice.call(racine.querySelectorAll('.diapo-vignettes button'));
    const liste = diapos.map(function (d) { return adresse(d.querySelector('img')); });
    const DUREE = 700;   // durée du glissement, en millisecondes
    let courant = 0, occupe = false;

    function preparer(i) {
      // On ne charge que la photo affichée et ses deux voisines : la page reste légère.
      [i, (i + 1) % n, (i - 1 + n) % n].forEach(function (k) { charger(diapos[k].querySelector('img')); });
    }
    function majInfos() {
      if (compteur) compteur.textContent = (courant + 1) + ' / ' + n;
      vignettes.forEach(function (v, k) {
        v.classList.toggle('active', k === courant);
        if (k === courant) {
          const bande = v.parentElement;
          bande.scrollLeft = v.offsetLeft - (bande.clientWidth - v.offsetWidth) / 2;
        }
      });
    }
    function aller(cible, sens) {
      if (occupe || cible === courant) return;
      occupe = true;
      const sortante = diapos[courant], entrante = diapos[cible];
      preparer(cible);
      // La nouvelle photo se place hors champ, puis les deux glissent ensemble.
      entrante.style.transition = 'none';
      entrante.style.transform = 'translateX(' + (sens * 100) + '%)';
      entrante.style.visibility = 'visible';
      entrante.getBoundingClientRect();   // force le navigateur à prendre en compte la position de départ
      const t = 'transform ' + DUREE + 'ms ease';
      entrante.style.transition = t;
      sortante.style.transition = t;
      entrante.style.transform = 'translateX(0)';
      sortante.style.transform = 'translateX(' + (-sens * 100) + '%)';
      window.setTimeout(function () {
        sortante.classList.remove('active');
        entrante.classList.add('active');
        [sortante, entrante].forEach(function (d) {
          d.style.transition = ''; d.style.transform = ''; d.style.visibility = '';
        });
        courant = cible;
        majInfos();
        occupe = false;
      }, DUREE + 30);
    }
    function suivante() { aller((courant + 1) % n, 1); }
    function precedente() { aller((courant - 1 + n) % n, -1); }

    const bSuiv = racine.querySelector('.fleche.suiv');
    const bPrec = racine.querySelector('.fleche.prec');
    if (bSuiv) bSuiv.addEventListener('click', suivante);
    if (bPrec) bPrec.addEventListener('click', precedente);
    vignettes.forEach(function (v, k) {
      v.addEventListener('click', function () { aller(k, k > courant ? 1 : -1); });
    });
    const scene = racine.querySelector('.diapo-scene');
    surGlissement(scene, function (sens) { sens > 0 ? suivante() : precedente(); });
    scene.addEventListener('click', function (e) {
      if (e.target.tagName === 'IMG') ouvrirVisionneuse(liste, courant);
    });
    racine.setAttribute('tabindex', '0');
    racine.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') suivante();
      if (e.key === 'ArrowLeft') precedente();
    });

    diapos[0].classList.add('active');
    preparer(0);
    majInfos();
  });

  /* 5. CARROUSELS ---------------------------------------------------------- */
  document.querySelectorAll('.carrousel').forEach(function (racine) {
    const piste = racine.querySelector('.carrousel-piste');
    const figures = Array.prototype.slice.call(piste.querySelectorAll('figure'));
    const liste = figures.map(function (f) { return adresse(f.querySelector('img')); });

    function premiereVisible() {
      // Index de la première photo dont le bord gauche est dans le champ.
      for (let i = 0; i < figures.length; i++) {
        if (figures[i].offsetLeft >= piste.scrollLeft - 2) return i;
      }
      return figures.length - 1;
    }
    function aller(sens) {
      const fin = piste.scrollWidth - piste.clientWidth;
      let i = premiereVisible() + sens;
      if (sens > 0 && piste.scrollLeft >= fin - 2) i = 0;                 // au bout : retour au début
      if (i < 0) { piste.scrollLeft = fin; return; }                      // au début : saut à la fin
      i = Math.max(0, Math.min(figures.length - 1, i));
      piste.scrollLeft = figures[i].offsetLeft;
    }
    racine.querySelector('.fleche.suiv').addEventListener('click', function () { aller(1); });
    racine.querySelector('.fleche.prec').addEventListener('click', function () { aller(-1); });
    figures.forEach(function (f, i) {
      f.addEventListener('click', function () { ouvrirVisionneuse(liste, i); });
    });
  });

  /* 6. MOSAÏQUES ----------------------------------------------------------- */
  document.querySelectorAll('.mosaique').forEach(function (racine) {
    const images = Array.prototype.slice.call(racine.querySelectorAll('img'));
    const liste = images.map(adresse);
    images.forEach(function (img, i) {
      img.addEventListener('click', function () { ouvrirVisionneuse(liste, i); });
    });
  });

  /* 7. FORMULAIRE DE CONTACT ----------------------------------------------- */
  // Netlify Forms reçoit le message : on l'envoie sans quitter la page,
  // puis on affiche un mot de confirmation.
  const formulaire = document.querySelector('form[data-netlify]');
  if (formulaire) {
    const retour = formulaire.querySelector('.retour');
    const bouton = formulaire.querySelector('button[type="submit"]');
    formulaire.addEventListener('submit', function (e) {
      e.preventDefault();
      bouton.disabled = true;
      const donnees = new URLSearchParams(new FormData(formulaire)).toString();
      fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: donnees
      }).then(function (reponse) {
        if (!reponse.ok) throw new Error('Réponse ' + reponse.status);
        formulaire.reset();
        retour.textContent = 'Merci pour votre message ! Je vous réponds très vite.';
      }).catch(function () {
        retour.textContent = "L'envoi n'a pas fonctionné. Réessayez, ou écrivez-moi directement.";
      }).then(function () {
        retour.hidden = false;
        bouton.disabled = false;
      });
    });
  }
})();
