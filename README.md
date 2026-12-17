# Test de tempérament

[![CI](https://github.com/EmanuelUntesu/test-temperament/actions/workflows/ci.yml/badge.svg)](https://github.com/EmanuelUntesu/test-temperament/actions/workflows/ci.yml)

Application web Django pour découvrir son tempérament (colérique, sanguin, flegmatique, mélancolique) à partir d'un questionnaire de 80 affirmations.

**Démo :** _lien à ajouter après la mise en ligne_

![Page d'accueil](docs/captures/accueil.png)

## Ce que fait l'application

- Le test se passe **sans compte**, en 8 étapes de 10 questions, avec une barre de progression. Les réponses sont gardées dans le navigateur si on ferme la page.
- Le résultat affiche un **graphique radar**, le tempérament dominant, ses points forts et quelques pistes de progression.
- On peut **télécharger le résultat en PDF** ou créer un **lien de partage** (désactivable à tout moment).
- Avec un compte, on retrouve l'**historique** et un graphique d'**évolution** dans le temps. Les tests faits avant l'inscription sont rattachés automatiquement.
- Interface en **français, anglais et roumain** (selon la langue du navigateur, anglais par défaut), **mode sombre**, adaptée au mobile et utilisable au clavier.
- Dans l'admin Django, une page de **statistiques anonymes** (nombre de tests, moyennes, répartition des profils).

| Questionnaire | Résultat |
|---|---|
| ![Questionnaire](docs/captures/questionnaire.png) | ![Résultat](docs/captures/resultat.png) |

| Historique | Mode sombre | Mobile |
|---|---|---|
| ![Historique](docs/captures/historique.png) | ![Mode sombre](docs/captures/resultat-sombre.png) | ![Mobile](docs/captures/mobile.png) |

## Choix techniques

- **Django 6**, SQLite, Gunicorn et WhiteNoise. Pas de framework front : du HTML, du CSS et un peu de JavaScript.
- Les graphiques sont générés en **SVG côté serveur** : ils s'affichent sans librairie JS et suivent le thème clair/sombre.
- Le PDF est produit avec **ReportLab**.
- Chaque résultat a un identifiant **UUID** : impossible de deviner l'adresse du résultat de quelqu'un d'autre. Un résultat est privé tant que son propriétaire ne l'a pas partagé.
- Le questionnaire marche aussi sans JavaScript (toutes les questions sur une page, validation côté serveur).
- **Tests automatiques** (calcul, parcours anonyme, partage, PDF, historique, admin, langues) lancés par GitHub Actions à chaque push, avec un build de l'image Docker.

```
temperament/
├── calcul.py       # grille de correction et barèmes
├── questions.py    # les 80 affirmations
├── contenu.py      # descriptions, points forts, conseils
├── graphiques.py   # coordonnées des graphiques SVG
├── pdf.py          # export PDF
├── views.py
└── tests.py
```

## Lancer en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis mettre DEBUG=True
python manage.py migrate
python manage.py runserver
```

Tests : `python manage.py test`

## Mise en production (Proxmox, conteneur LXC)

1. Créer un LXC Debian (non privilégié), avec les options **nesting** et **keyctl** activées. 1 vCPU, 1 Go de RAM et 8 Go de disque suffisent.
2. Dans le conteneur, installer Docker : `curl -fsSL https://get.docker.com | sh`
3. Récupérer le code et préparer la configuration :
   ```bash
   git clone https://github.com/EmanuelUntesu/test-temperament.git
   cd test-temperament
   mkdir -p data && chown 1000:1000 data   # l'appli ne tourne pas en root
   cp .env.example .env
   nano .env   # SECRET_KEY, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS, DOMAINE
   ```
4. Démarrer :
   - avec un reverse proxy déjà en place (Nginx Proxy Manager...) : `docker compose up -d`, puis pointer le proxy vers le port 8000 du LXC ;
   - sinon, Caddy s'occupe du HTTPS : `docker compose --profile https up -d` (le domaine doit pointer vers votre IP publique, ports 80 et 443 redirigés vers le LXC).
5. Créer un compte admin : `docker compose exec web python manage.py createsuperuser`

La base SQLite est dans `./data`. Pour la sauvegarder, il suffit de copier ce dossier (ou d'utiliser les sauvegardes Proxmox du LXC).

Mise à jour : `git pull && docker compose up -d --build`

## Historique

La version 1 (une seule page de 80 questions, compte obligatoire) reste disponible dans l'historique Git (commit `06a6db9`).

---

Ce test est un outil de réflexion personnelle, pas un diagnostic psychologique.
