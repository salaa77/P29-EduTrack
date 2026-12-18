# Tests EduTrack — Backend et authentification

## Prerequis

- Environnement Python edutrack et dependances de requirements.txt.
- Serveur MongoDB local demarre.
- Configuration .env valide (voir .env.example).

Depuis la racine du projet :

```bat
conda activate edutrack
python -m pytest --collect-only -q
python -m pytest --cov=backend --cov-report=term-missing --cov-report=html --cov-fail-under=95
```

La suite de livraison comprend 265 cas, dont 13 contrôles d’authentification.
Le [workflow backend](../.github/workflows/backend-ci.yml) exige au moins
95 % de couverture du paquet `backend`. Voir le [guide d’installation](../README.md)
pour utiliser un environnement virtuel Python à la place de Conda.

## Organisation

| Fichier | Couverture fonctionnelle |
| --- | --- |
| test_mongodb_validation.py | Validation native MongoDB ($jsonSchema et $expr) |
| test_mongodb_indexes.py | Index uniques et composes, index multikey |
| test_advanced_analytics.py | Six agregations avancees |
| test_advanced_api.py | Contrats HTTP des six routes avancees |
| test_analytics.py | Indicateurs, jointures, regroupements, classement et historique |
| test_crud.py | Creation, lecture, modification, suppression, upsert et references |
| test_integrity.py | Detection des orphelins, doublons, migration de validateurs |
| test_api.py | Routes principales et codes HTTP, erreurs MongoDB simulees |
| test_auth.py | Sessions, rôles, isolation des dossiers, CSRF, contraintes et provisionnement |
| test_schemas.py | Validation des entrees Pydantic |
| test_database.py | Configuration et diagnostic de connexion simule |

## Isolation et reproductibilite

Les tests d'integration creent des bases portant un nom aleatoire
`edutrack_test_<uuid>` sur le serveur configure. Les collections, leurs
validateurs et leurs index sont construits par les fonctions versionnees
de `scripts/init_db.py`, et non par une copie de la base de demonstration.

Les tests des index et des validateurs utilisent une base dediee a la
session. Les autres tests d'integration utilisent une base temporaire
separee par test. Le jeu deterministe contient quatre etudiants, un module,
trois activites et trois evaluations (notes 4, 10, 18 ; progressions
20, 50, 100). Les moyennes attendues peuvent etre calculees a la main.

La fixture redirige les modules applicatifs vers la base temporaire, puis
supprime cette base dans un bloc finally. Elle ne supprime ni ne modifie
edutrack_db. Une interruption forcee du processus peut laisser une base de
test temporaire. Utiliser un serveur local/test uniquement, pas de serveur
de production.

## Verification apres execution

```bat
python -c "from backend.database import db; print([(c, db[c].count_documents({})) for c in sorted(db.list_collection_names())])"
```

Dataset de demonstration attendu : 80 etudiants, 2 modules, 480 activites,
480 evaluations, si aucune modification metier n'a ete faite depuis le seed.

La couverture mesure le code execute, pas l'absence de bugs.
Les tests d'integration exigent un serveur MongoDB reel. Les erreurs de
connexion simulees testent le comportement logiciel et ne remplacent pas
les tests d'integration.

## Limites connues du backend

- Le serveur MongoDB local est standalone : la suppression en cascade
  sur trois collections n'est pas atomique en cas de panne partielle.
- L'integrite referentielle est controlee par le CRUD et l'audit ; des
  ecritures directes hors API peuvent contourner les references.
- La coherence progression/statut est imposee par MongoDB, mais la regle
  progression 0 => temps et tentatives 0 est actuellement imposee par l'API.
- Le score de risque est un indicateur heuristique sur donnees fictives,
  et non une prediction ML validee.
- Les tests API ouvrent de vraies sessions sur des comptes temporaires.
  Le périmètre de couverture Python exclut l’interface React.

Ces points ne sont pas corriges par l'ajout des tests.
