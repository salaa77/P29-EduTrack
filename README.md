# EduTrack · Intelligence pédagogique

[![EduTrack Backend CI](https://github.com/salaa77/P29-EduTrack/actions/workflows/backend-ci.yml/badge.svg?branch=main)](https://github.com/salaa77/P29-EduTrack/actions/workflows/backend-ci.yml)
[![EduTrack Frontend CI](https://github.com/salaa77/P29-EduTrack/actions/workflows/frontend-ci.yml/badge.svg?branch=main)](https://github.com/salaa77/P29-EduTrack/actions/workflows/frontend-ci.yml)

**Projet universitaire P29 — MongoDB et suivi des apprentissages.** EduTrack rapproche les activités et les évaluations pour examiner la progression d’un étudiant, comparer les groupes et repérer les chapitres qui méritent un accompagnement. Le jeu de démonstration est entièrement fictif.

| Portail | Usages |
|---|---|
| Enseignant | Consulter les indicateurs, rechercher et gérer les étudiants, saisir une activité ou une note, comparer les modules et examiner les alertes. |
| Étudiant | Retrouver ses propres résultats, le temps passé, les tentatives, les chapitres terminés et les évaluations disponibles, en lecture seule. |

[Installation](#installation-sous-windows) · [API](#api-rest) · [Analyses](#les-15-analyses-nosql) · [Démonstration](#démonstration-en-cinq-étapes)

## Architecture technique

```mermaid
flowchart LR
    E[Enseignant] --> UI[React]
    S[Étudiant] --> UI
    UI -->|HTTP /api| V[Proxy Vite]
    V -->|REST JSON| F[FastAPI]
    F --> A[Sessions et rôles]
    A -->|teacher| T[Gestion et analyses]
    A -->|student| P[Dossier personnel]
    A --> M[PyMongo]
    T --> M
    P --> M
    M --> D[(MongoDB)]
```

Le navigateur reste sur une seule origine. Vite retire le préfixe `/api` avant de transmettre les requêtes. FastAPI détermine les droits à chaque requête protégée. Les pipelines s’exécutent dans MongoDB et React affiche leurs résultats.

| Couche | Technologies utilisées |
|---|---|
| Données | MongoDB, PyMongo, Faker pour la génération |
| API | Python, FastAPI, Uvicorn, Pydantic, python-dotenv, argon2-cffi |
| Interface | React, Vite, React Router, Axios, Tailwind CSS, Recharts, Lucide, react-hot-toast |
| Qualité | pytest, pytest-cov, TestClient, ESLint, GitHub Actions |

### Organisation du dépôt

| Chemin | Contenu |
|---|---|
| [backend/](backend/) | [API](backend/main.py), [authentification](backend/auth.py), [CRUD](backend/crud.py), [schémas](backend/schemas.py), [intégrité](backend/integrity.py) et analyses |
| [scripts/](scripts/) | Création, génération, provisionnement, requêtes et benchmark |
| [frontend/src/](frontend/src/) | [Navigation](frontend/src/App.jsx), [client HTTP](frontend/src/api/api.js), pages, composants et hooks |
| [tests/](tests/) | Tests unitaires et d’intégration avec bases temporaires |
| [docs/](docs/) | [Comptes](docs/authentification.md) et [stratégie de test](docs/testing.md) |
| [.github/workflows/](.github/workflows/) | Vérifications automatisées Python et React |

## Modèle documentaire MongoDB

**1 042 documents pédagogiques** après initialisation. Les six chapitres sont imbriqués dans deux documents de module et ne s’ajoutent pas au total.

| Collection | Nombre | Structure et relations |
|---|---:|---|
| `students` | 80 | `student_id`, nom, prénom, e-mail, statut, date d’inscription et groupe G1 à G4, 20 étudiants par groupe |
| `courses` | 2 | `course_id`, titre et tableau `chapters` contenant trois objets avec `chapter_id`, `title` et `order` |
| `activities` | 480 | Une activité par couple étudiant–chapitre avec référence au module, progression, statut, minutes et tentatives |
| `evaluations` | 480 | Une note par couple étudiant–chapitre avec référence au module, barème et date |

Les chapitres se lisent avec leur module. Les activités et les notes évoluent indépendamment et se regroupent par étudiant, chapitre ou module sans dupliquer les fiches. Les jointures utilisent notamment `$lookup` et `$unwind`.

**Authentification, comptée séparément.** `users` conserve le rôle, l’adresse de connexion, le hachage Argon2id et, pour un étudiant, le matricule et la référence MongoDB à sa fiche. `sessions` associe le condensat SHA-256 du jeton à un utilisateur et à une expiration. `login_attempts` conserve des compteurs temporaires. Le nombre de documents techniques varie avec l’utilisation.

## Installation sous Windows

Utiliser PowerShell, Git, **Python 3.11**, **Node.js 24** avec npm et une instance MongoDB locale démarrée sur le port 27017. La CI utilise MongoDB 8.0. Le compte MongoDB doit pouvoir créer les collections, validateurs et index. Les tests nécessitent aussi la création et la suppression de bases temporaires.

### 1. Cloner et installer

```powershell
git clone https://github.com/salaa77/P29-EduTrack.git
Set-Location P29-EduTrack
python --version
node --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
Push-Location frontend
npm.cmd ci
Pop-Location
```

Les commandes Python ci-dessous utilisent directement l’interpréteur de l’environnement virtuel. Les dépendances sont décrites dans [requirements.txt](requirements.txt) et verrouillées côté React dans [package-lock.json](frontend/package-lock.json).

### 2. Configurer la connexion

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m backend.database
```

Le diagnostic doit confirmer la connexion et afficher le nom de la base ciblée. **Avant toute initialisation, vérifier ce nom** et choisir une base vide pour une nouvelle démonstration. Une variable déjà définie dans PowerShell prend le dessus sur le fichier local.

| Variable | Valeur locale ou usage |
|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` dans [.env.example](.env.example) |
| `MONGO_DB` | `edutrack_db` par défaut. Utiliser un nom distinct si une démonstration existe déjà. |
| `EDUTRACK_ORIGINS` | Facultative côté API. Origines autorisées par défaut `http://localhost:5173` et `http://127.0.0.1:5173`, séparées par une virgule sans espace. |
| `EDUTRACK_API` | Facultative pour le processus Vite. Cible par défaut `http://127.0.0.1:8000`. Voir [frontend/.env.example](frontend/.env.example) et [vite.config.js](frontend/vite.config.js). |

Aucun fichier de configuration frontend supplémentaire n’est requis par défaut. Pour changer la cible, définir par exemple `$env:EDUTRACK_API = 'http://127.0.0.1:8001'` dans le terminal de Vite si FastAPI écoute sur 8001. Garder les secrets et les fichiers `.env` hors de Git.

### 3. Créer la base et les données fictives

Depuis la racine du dépôt, après vérification de la cible MongoDB, exécuter dans cet ordre les deux scripts.

```powershell
.\.venv\Scripts\python.exe -m scripts.init_db
.\.venv\Scripts\python.exe -m scripts.seed_data
```

[init_db.py](scripts/init_db.py) crée les collections et les index ou actualise les validateurs existants avec `collMod`. [seed_data.py](scripts/seed_data.py) fixe les graines de Faker et de `random` à 42 et la date d’inscription au 15 septembre 2026. Le chargement par lots utilise `UpdateOne`, `upsert` et `$setOnInsert`. Une relance ajoute les clés manquantes et conserve les documents présents, y compris les modifications manuelles. Les `_id` générés par MongoDB varient entre les bases.

### 4. Provisionner les comptes

```powershell
.\.venv\Scripts\python.exe -m scripts.init_auth --teacher enseignant@universite.ma --students STU001 STU002
```

Choisir l’adresse enseignant souhaitée. Saisir et confirmer dans le terminal un mot de passe distinct de 12 à 1 024 caractères pour chaque nouveau compte. La saisie est masquée. Les étudiants utilisent les adresses de leurs fiches affichées par le script. Les comptes existants sont conservés. Voir le [guide d’authentification](docs/authentification.md).

### 5. Démarrer les deux serveurs

Dans un premier terminal à la racine du dépôt, démarrer FastAPI.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Dans un second terminal à la racine, démarrer Vite.

```powershell
Set-Location frontend
npm.cmd run dev
```

Ouvrir [la connexion EduTrack](http://localhost:5173/login). Le port 5173 doit être libre. Le rôle renvoyé par le serveur détermine le portail.

## API REST

[État de MongoDB](http://127.0.0.1:8000/health) · [Swagger UI](http://127.0.0.1:8000/docs) · [Schéma OpenAPI](http://127.0.0.1:8000/openapi.json)

Les chemins ci-dessous sont ceux de FastAPI. Depuis le navigateur, l’application les appelle sous `/api` via Vite.

| Accès | Méthodes et routes |
|---|---|
| Public | `GET /`, `GET /health`, `POST /auth/login` |
| Session | `GET /auth/me`, `POST /auth/logout` pour révoquer le cookie et la session |
| Étudiant | `GET /auth/me/dashboard` renvoie le profil, les activités, les notes et le catalogue. Le serveur déduit le matricule de la session. |
| Enseignant | `GET /students` avec `group`, `status`, `skip` et `limit` (100 par défaut, 200 maximum), `POST /students` |
| Enseignant | `GET`, `PUT`, `DELETE` sur `/students/{student_id}` et `GET /courses` |
| Enseignant | `PUT /activities/{student_id}/{chapter_id}` et `PUT /evaluations/{student_id}/{chapter_id}` créent ou actualisent une valeur. |

Le cookie de session est `HttpOnly`, `SameSite=Strict` et `Secure` sous HTTPS. Le serveur vérifie l’expiration de huit heures, le compte et la fiche étudiante active. Les écritures exigent une origine autorisée et l’en-tête `X-EduTrack: 1`, connexion comprise. Utiliser l’interface Vite pour les écritures, car Swagger sur le port 8000 ne remplit pas ces conditions par défaut.

Les réponses distinguent session invalide (401), accès ou origine refusés (403), ressource absente (404), doublon (409), saisie invalide (422), trop de tentatives (429) et indisponibilité MongoDB (503).

## Les 15 analyses NoSQL

Les routes suivantes sont accessibles en `GET` au rôle enseignant. Les neuf premières figurent dans [analytics.py](backend/analytics.py), les six suivantes dans [advanced_analytics.py](backend/advanced_analytics.py).

| N° | Route | Traitement et résultat |
|---:|---|---|
| 1 | `/analytics/overview` | Effectifs, moyennes et activités terminées. Le taux de réussite mesure la part des évaluations notées au moins 10/20. |
| 2 | `/analytics/students/{student_id}` | Profil, moyennes, extrêmes des notes, temps et tentatives cumulés. |
| 3 | `/analytics/groups` | Jointure des évaluations avec les fiches, effectif évalué distinct, moyenne et réussite par groupe. |
| 4 | `/analytics/at-risk` | Alerte si moyenne sous 10/20 ou progression sous 50 % par défaut. Seuils réglables par `score_threshold` et `progress_threshold`. |
| 5 | `/analytics/top-students` | Classement par moyenne puis progression, limité par `limit`. |
| 6 | `/analytics/chapters` | Dépliage des chapitres, moyenne, progression et volume d’évaluations. |
| 7 | `/analytics/students/{student_id}/evaluations` | Recherche des notes disponibles, triées par date. |
| 8 | `/analytics/activity-distribution` | Comptage des activités par statut. |
| 9 | `/analytics/students/{student_id}/chapters` | Rapprochement des activités avec les titres des modules et des chapitres. |
| 10 | `/analytics/advanced/score-distribution` | Répartition et moyenne par tranche de notes avec `$bucket`. |
| 11 | `/analytics/advanced/course-performance` | Moyenne, réussite et nombre d’évaluations par module. |
| 12 | `/analytics/advanced/engagement` | Temps, tentatives, effectifs et progression par chapitre. |
| 13 | `/analytics/advanced/monthly-performance` | Moyenne et volume par mois avec `$dateToString`. |
| 14 | `/analytics/advanced/student-risk` | Score heuristique par étudiant et niveau de vigilance. |
| 15 | `/analytics/advanced/evaluation-profile` | `$facet` calcule le résumé statistique, l’écart-type de population, les tranches et les réussites ou échecs. |

**Interprétation du risque.** L’analyse 14 calcule `60 × (1 − moyenne / 20) + 40 × (1 − progression en % / 100)` et arrondit à deux décimales. Le niveau est faible sous 35, modéré de 35 inclus à 60 exclu et élevé dès 60. Sans activité ou sans évaluation, le score est absent. Cette heuristique d’aide au suivi ne constitue ni un diagnostic ni une prédiction validée par IA. Elle est distincte des seuils simples de l’analyse 4.

## Validation, indexation et benchmark

Pydantic borne les notes de 0 à 20, la progression de 0 à 100 et impose des entiers non négatifs pour les minutes et tentatives. À 0 % de progression, l’API exige zéro minute et zéro tentative.

MongoDB applique `$jsonSchema` et `$expr` pour contrôler les documents, la cohérence progression–statut et l’unicité des identifiants et des ordres dans chaque tableau de chapitres. L’index unique multikey sur `chapters.chapter_id` empêche la réutilisation d’un identifiant entre modules. Les index composés uniques sur `(student_id, chapter_id)` empêchent les doublons dans chaque collection de suivi. Les index TTL nettoient les sessions et compteurs expirés.

Depuis la racine, exécuter les analyses et le benchmark en lecture seule.

```powershell
.\.venv\Scripts\python.exe -m scripts.test_queries
.\.venv\Scripts\python.exe -m scripts.test_advanced_queries
.\.venv\Scripts\python.exe -m scripts.benchmark_indexes
```

[benchmark_indexes.py](scripts/benchmark_indexes.py) compare un parcours naturel forcé, un index imposé et le plan automatique avec `explain` en mode `executionStats`. Il vérifie que les trois plans renvoient le même nombre de documents.

| Recherche | Parcours naturel | Index imposé | Plan automatique |
|---|---:|---:|---:|
| Étudiant STU001 | 80 | 1 | 1 |
| Groupe G1 | 80 | 20 | 20 |
| Activités de STU001 | 480 | 6 | 6 |
| Activité STU001 / CH01 | 480 | 1 | 1 |
| Évaluations de CH06 | 480 | 80 | 80 |
| Notes sous 10 | 480 | 194 | 194 |

Ces chiffres mesurent les **documents examinés** sur une base temporaire régénérée avec MongoDB 9.0.8. Ils ne garantissent pas un gain de latence. Le plan automatique peut varier.

## Tests et intégration continue

À la racine, avec MongoDB démarré, exécuter les contrôles suivants.

```powershell
.\.venv\Scripts\python.exe -m pytest --cov=backend --cov-report=term-missing --cov-fail-under=95
Push-Location frontend
npm.cmd run lint
npm.cmd run build
Pop-Location
```

Les [fixtures](tests/conftest.py) isolent les écritures dans des bases `edutrack_test_<uuid>` supprimées après les tests. Le contrôle local de livraison a exécuté **265 tests** avec **100 % de couverture des lignes du backend**. Les scripts d’initialisation et l’interface sont hors de ce périmètre.

Les deux workflows se déclenchent sur push, demande de fusion ou lancement manuel.

- [EduTrack Backend CI](.github/workflows/backend-ci.yml) utilise Python 3.11, MongoDB 8.0 et un seuil de couverture de 95 %.
- [EduTrack Frontend CI](.github/workflows/frontend-ci.yml) utilise Node.js 24, `npm ci`, ESLint et le build Vite. Aucun script de tests frontend n’est déclaré.

## Démonstration en cinq étapes

1. Vérifier `/health`, puis ouvrir le portail enseignant et retrouver les 80 étudiants, les deux modules et les 480 évaluations.
2. Filtrer le groupe G1, ouvrir STU001 et rapprocher les minutes, les tentatives et les notes des six chapitres.
3. Comparer deux modules et examiner les alertes. Expliquer pourquoi le seuil simple et le score pondéré peuvent classer différemment un dossier.
4. Se déconnecter, ouvrir STU001 puis STU002 et vérifier que chaque dossier est personnel. Utiliser deux profils de navigateur pour des sessions simultanées.
5. Lancer le benchmark et comparer les documents examinés pour une activité précise. Cette démonstration ne nécessite aucune modification pédagogique.

## Limites et perspectives

- Une seule note est conservée par étudiant et chapitre. Une nouvelle saisie remplace la note et la date. Un historique des versions nécessiterait un modèle supplémentaire.
- Le catalogue est commun. Des inscriptions par module permettraient de restreindre les contenus.
- L’intégrité référentielle repose sur l’API et les audits. La suppression d’un étudiant entraîne celle des activités et évaluations par écritures successives, sans transaction sur le serveur autonome.
- Les scripts directs utilisent les droits MongoDB du processus. `scripts.test_crud` écrit dans la base configurée et `scripts.strengthen_db` modifie les validateurs. Les réserver à une base dédiée. `scripts/demo_mongosh.js` lit explicitement `edutrack_db` et réalise son CRUD dans une base temporaire.
- Le projet vise une démonstration locale. Une ouverture publique demanderait notamment une configuration HTTPS, des permissions MongoDB adaptées, des sauvegardes, une supervision et une revue de sécurité.
