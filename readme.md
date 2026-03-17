# Test de Tempérament / Test de Temperament
*(Projet à but éducatif / Proiect în scop educațional)*

🇫🇷 Démo en direct : l'application peut être testée à l'adresse suivante : https://test-temperament.idealpromotion2024.diskstation.me/

🇷🇴 Demo Live: aplicația poate fi testată la adresa: https://test-temperament.idealpromotion2024.diskstation.me/

---

## 🇫🇷 Français

### À propos du projet
Il s'agit d'une application web développée avec **Django** pour l'évaluation du tempérament basée sur les quatre typologies classiques : **Colérique, Sanguin, Phlégmatique et Mélancolique**. Ce projet a été conçu dans un **but purement éducatif** pour démontrer l'intégration d'une application Python/Django dans un environnement de production domestique (NAS Synology via Docker).

### Fonctionnalités
- **Authentification complète** : Inscription, Connexion et Déconnexion des utilisateurs.
- **Test Interactif** : 80 questions avec validation stricte (aucune omission possible).
- **Résultats Visuels** : Graphiques de progression colorés et statistiques par tempérament.
- **Historique** : Accès aux résultats des tests précédents pour chaque utilisateur.
- **Architecture de Production** : Utilisation de Gunicorn et WhiteNoise pour une gestion optimale des fichiers statiques en mode `DEBUG=False`.
- **Déploiement Robuste** : Configuration optimisée pour Docker et Reverse Proxy (HTTPS).

### Technologies
- **Backend** : Python 3.11+ / Django 6.0
- **Frontend** : HTML5, CSS3, JavaScript (Vanilla)
- **Serveur Web** : Gunicorn + WhiteNoise
- **Conteneurisation** : Docker & Docker Compose

---

## 🇷🇴 Română

### Despre proiect
Aceasta este o aplicație web dezvoltată în **Django** pentru evaluarea temperamentului bazată pe cele patru tipologii clasice: **Coleric, Sangvin, Flegmatic și Melancolic**. Proiectul a fost creat în **scop educațional** pentru a exemplifica procesul complet de dezvoltare și deploy al unei aplicații Python într-un mediu containerizat.

### Funcționalități
- **Autentificare completă**: Înregistrare utilizator, Login și Logout.
- **Test Interactiv**: 80 de întrebări cu validare (nu se pot omite întrebări).
- **Rezultate Vizuale**: Grafice de progres colorate pentru fiecare temperament.
- **Istoric**: Posibilitatea de a vedea toate testele efectuate anterior.
- **Gata pentru Producție**: Configurat cu Gunicorn și WhiteNoise pentru performanță ridicată cu `DEBUG=False`.
- **Design Responsiv**: Stil modern, adaptat pentru orice dispozitiv.

### Tehnologii folosite
- **Backend**: Python 3.11+ / Django 6.0
- **Frontend**: HTML5, CSS3 (Flexbox/Grid)
- **Server**: Gunicorn & WhiteNoise
- **Containerizare**: Docker & Docker Compose (Optimizat pentru Synology Container Manager)

---

## 🚀 Instalare și Rulare / Installation et Exécution

### Docker (Recomandat / Recommandé)
1. **Clonează repository-ul / Cloner le dépôt** :
   ```bash
   git clone [https://github.com/EmanuelUntesu/test-temperament.git](https://github.com/EmanuelUntesu/test-temperament.git)
   cd test-temperament