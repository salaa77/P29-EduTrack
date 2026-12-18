# EduTrack · Intelligence pédagogique

## Première utilisation locale

Depuis la racine du dépôt, dans l’environnement Python du projet, vérifier que MongoDB fonctionne et que le fichier local `.env` ignoré par Git contient `MONGO_URI` et `MONGO_DB` pointant vers la base pédagogique existante. Ne pas réimporter le dataset.

```powershell
python -m pip install -r requirements.txt
python -m scripts.init_auth --teacher enseignant@universite.ma --students STU001 STU002
```

Remplacer l’adresse enseignant par celle souhaitée. Le terminal demande deux saisies masquées par nouveau compte, de 12 à 1 024 caractères. Utiliser des mots de passe distincts. Les étudiants se connectent avec l’adresse de leur fiche au moment du provisionnement. Le script affiche les adresses et ne remplace aucun compte ou mot de passe. Pour ajouter un autre étudiant, relancer la commande avec la même adresse enseignant et son matricule après `--students`. Une modification ultérieure de l’adresse pédagogique ne modifie pas automatiquement l’identifiant de connexion.

Le script crée ou met à jour les validateurs et les index des collections d’authentification. Il lit les fiches pédagogiques sans les modifier. Le champ `users.active` permet de désactiver un compte. L’accès étudiant exige également une fiche active avec le même matricule et le même identifiant MongoDB. Une fiche supprimée puis recréée nécessite un nouveau rattachement administratif.

## Démarrage

Premier terminal à la racine du dépôt

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Second terminal à la racine du dépôt

```powershell
cd frontend
npm ci
npm run dev
```

Ouvrir http://localhost:5173/login. Pour comparer deux comptes simultanément, utiliser deux profils de navigateur séparés. Les onglets d’un même profil partagent le cookie.

## Fonctionnement

- Vite relaie `/api` vers FastAPI sur le port 8000. Les requêtes d’écriture exigent une origine autorisée et l’en-tête `X-EduTrack: 1`, y compris la connexion et la déconnexion. Aucune autorisation CORS interorigine n’est requise. Pour changer d’origine, définir `EDUTRACK_ORIGINS` côté API avec des origines exactes séparées par des virgules, sans espace ni barre finale. Pour changer de cible, définir `EDUTRACK_API` dans le processus lançant Vite.
- `POST /auth/login` vérifie le hachage Argon2id. Par fenêtre fixe de cinq minutes, huit essais par couple IP et adresse, quarante par IP, réussites incluses. Derrière le proxy de développement, les clients peuvent partager l’IP de ce proxy.
- Le cookie HttpOnly, SameSite Strict et Secure sous HTTPS contient un jeton aléatoire. Seul son condensat SHA-256 sert de clé dans `sessions`. La session expire après huit heures. Chaque requête protégée contrôle la date et le compte. Les index TTL nettoient les sessions et les compteurs. `POST /auth/logout` supprime la session.
- `GET /auth/me` renvoie l’adresse et le rôle. Les routes métier historiques exigent le rôle enseignant. `GET /auth/me/dashboard` fournit au seul étudiant son dossier, ses activités et ses notes avec le catalogue commun. Le modèle existant ne définit pas d’inscriptions par module.
- Cette configuration vise la démonstration locale. Hors poste local, utiliser HTTPS et un proxy de même origine configuré pour relayer `/api` et les informations de connexion de confiance. Ne pas exposer le serveur de développement Vite.

## Vérifications

```powershell
python -m pytest --cov=backend --cov-report=term-missing --cov-fail-under=95
cd frontend
npm run lint
npm run build
```

Les tests créent puis suppriment des bases MongoDB temporaires avec le préfixe `edutrack_test_`. Les permissions MongoDB doivent le permettre.
