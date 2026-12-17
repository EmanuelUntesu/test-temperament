// Petits comportements côté navigateur. Tout fonctionne aussi sans JavaScript :
// le questionnaire s'affiche alors sur une seule page.

(function () {
  "use strict";

  // --- Thème clair / sombre ---
  var racine = document.documentElement;
  var boutonTheme = document.querySelector("[data-bouton-theme]");
  if (boutonTheme) {
    boutonTheme.addEventListener("click", function () {
      var sombreActuel = racine.dataset.theme
        ? racine.dataset.theme === "sombre"
        : window.matchMedia("(prefers-color-scheme: dark)").matches;
      var nouveau = sombreActuel ? "clair" : "sombre";
      racine.dataset.theme = nouveau;
      localStorage.setItem("theme", nouveau);
    });
  }

  // --- Afficher / masquer le mot de passe ---
  document.querySelectorAll("[data-voir-mdp]").forEach(function (bouton) {
    var champ = bouton.parentElement.querySelector("input");
    var texteAfficher = bouton.textContent;
    bouton.addEventListener("click", function () {
      var visible = champ.type === "text";
      champ.type = visible ? "password" : "text";
      bouton.setAttribute("aria-pressed", String(!visible));
      bouton.textContent = visible ? texteAfficher : "•••";
    });
  });

  // --- Copier le lien de partage ---
  document.querySelectorAll("[data-copier]").forEach(function (bouton) {
    bouton.addEventListener("click", function () {
      var champ = document.querySelector(bouton.dataset.copier);
      var initial = bouton.textContent;
      var fini = function () {
        bouton.textContent = bouton.dataset.copieOk;
        setTimeout(function () { bouton.textContent = initial; }, 2000);
      };
      if (navigator.clipboard) {
        navigator.clipboard.writeText(champ.value).then(fini);
      } else {
        champ.select();
        document.execCommand("copy");
        fini();
      }
    });
  });

  // --- Confirmation avant suppression ---
  document.querySelectorAll("form[data-confirmer]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      if (!window.confirm(form.dataset.confirmer)) e.preventDefault();
    });
  });

  // --- Questionnaire en plusieurs étapes ---
  var quiz = document.querySelector("[data-quiz]");
  if (!quiz) return;

  var CLE = "temperament-reponses";
  var CLE_DEBUT = "temperament-debut";    // heure de début, pour la durée du test
  var CLE_ETAPES = "temperament-etapes";  // étapes déjà signalées pour les statistiques
  var etapes = Array.prototype.slice.call(quiz.querySelectorAll("[data-etape]"));
  var questions = Array.prototype.slice.call(quiz.querySelectorAll("[data-question]"));
  var btnPrec = quiz.querySelector("[data-precedent]");
  var btnSuiv = quiz.querySelector("[data-suivant]");
  var btnEnvoyer = quiz.querySelector("[data-envoyer]");
  var erreur = quiz.querySelector("[data-erreur]");
  var texteEtape = quiz.querySelector("[data-etape-texte]");
  var compteur = quiz.querySelector("[data-compteur]");
  var barre = quiz.querySelector("[data-barre]");
  var courante = 0;

  var total = questions.length;

  function repondue(q) { return !!q.querySelector("input:checked"); }
  function manquantes(etape) {
    return Array.prototype.slice.call(etape.querySelectorAll("[data-question]")).filter(function (q) { return !repondue(q); });
  }

  function sauvegarder() {
    var data = {};
    quiz.querySelectorAll("input[type=radio]:checked").forEach(function (r) { data[r.name] = r.value; });
    try { localStorage.setItem(CLE, JSON.stringify(data)); } catch (e) { /* stockage plein ou désactivé */ }
  }

  function restaurer() {
    // Si le serveur a renvoyé des réponses (erreur de validation), on les garde telles quelles
    if (quiz.querySelector("input:checked")) return;
    var data;
    try { data = JSON.parse(localStorage.getItem(CLE) || "{}"); } catch (e) { data = {}; }
    Object.keys(data).forEach(function (nom) {
      var input = quiz.querySelector('input[name="' + nom + '"][value="' + data[nom] + '"]');
      if (input) input.checked = true;
    });
  }

  function majProgression() {
    var n = questions.filter(repondue).length;
    questions.forEach(function (q) { q.classList.toggle("question--repondue", repondue(q)); });
    compteur.textContent = n + " / " + total;
    barre.setAttribute("aria-valuenow", n);
    barre.firstElementChild.style.width = (n / total * 100) + "%";
  }

  function lire(cle, defaut) {
    try { return JSON.parse(localStorage.getItem(cle)) || defaut; } catch (e) { return defaut; }
  }
  function ecrire(cle, valeur) {
    try { localStorage.setItem(cle, JSON.stringify(valeur)); } catch (e) { /* rien */ }
  }

  // Statistiques anonymes : on signale une seule fois chaque étape atteinte
  function signalerEtape(numero) {
    var vues = lire(CLE_ETAPES, []);
    if (vues.indexOf(numero) !== -1 || !navigator.sendBeacon) return;
    var donnees = new FormData();
    donnees.append("n", numero);
    navigator.sendBeacon(quiz.dataset.urlEtape, donnees);
    vues.push(numero);
    ecrire(CLE_ETAPES, vues);
  }

  function afficher(index, focus) {
    courante = index;
    signalerEtape(index + 1);
    etapes.forEach(function (e, i) { e.classList.toggle("etape--active", i === index); });
    var derniere = index === etapes.length - 1;
    btnPrec.hidden = index === 0;
    btnSuiv.hidden = derniere;
    btnEnvoyer.hidden = !derniere;
    erreur.hidden = true;
    texteEtape.textContent = etapes[index].querySelector("legend").textContent.trim();
    if (focus) {
      etapes[index].scrollIntoView({ block: "start" });
      var premier = etapes[index].querySelector("input");
      if (premier) premier.focus({ preventScroll: true });
    }
  }

  function signalerManquantes(liste) {
    liste.forEach(function (q) { q.classList.add("question--manquante"); });
    erreur.hidden = false;
    liste[0].scrollIntoView({ block: "center" });
    liste[0].querySelector("input").focus({ preventScroll: true });
  }

  function suivant() {
    var liste = manquantes(etapes[courante]);
    if (liste.length) return signalerManquantes(liste);
    afficher(courante + 1, true);
  }

  // Démarrage
  if (!lire(CLE_DEBUT, 0)) ecrire(CLE_DEBUT, Date.now());
  quiz.querySelector("[data-progression]").hidden = false;
  quiz.querySelector("[data-sauvegarde]").hidden = false;
  restaurer();
  majProgression();

  var erreurServeur = quiz.querySelector(".question--manquante");
  var depart = 0;
  if (erreurServeur) {
    depart = etapes.indexOf(erreurServeur.closest("[data-etape]"));
  } else {
    // Reprendre à la première étape incomplète
    var incomplete = etapes.findIndex(function (e) { return manquantes(e).length > 0; });
    depart = incomplete === -1 ? etapes.length - 1 : incomplete;
  }
  afficher(depart, false);

  quiz.addEventListener("change", function (e) {
    if (e.target.type !== "radio") return;
    var q = e.target.closest("[data-question]");
    q.classList.remove("question--manquante");
    if (!quiz.querySelector(".etape--active .question--manquante")) erreur.hidden = true;
    sauvegarder();
    majProgression();
  });

  btnSuiv.addEventListener("click", suivant);
  btnPrec.addEventListener("click", function () { afficher(courante - 1, true); });

  quiz.addEventListener("submit", function (e) {
    // Entrée dans une étape intermédiaire = passer à la suivante
    if (courante < etapes.length - 1) {
      e.preventDefault();
      return suivant();
    }
    var premiere = etapes.findIndex(function (et) { return manquantes(et).length > 0; });
    if (premiere !== -1) {
      e.preventDefault();
      afficher(premiere, false);
      return signalerManquantes(manquantes(etapes[premiere]));
    }
    var debut = lire(CLE_DEBUT, 0);
    if (debut) quiz.querySelector("[data-duree]").value = Math.round((Date.now() - debut) / 1000);
    try {
      [CLE, CLE_DEBUT, CLE_ETAPES].forEach(function (c) { localStorage.removeItem(c); });
    } catch (err) { /* rien */ }
  });
})();
