# NexusAI

**Un assistant documentaire local pour les entreprises qui vendent des solutions et du matériel.**

L'utilisateur discute dans un chat, ajoute ses fichiers et pose ses questions. L'assistant répond à partir des documents, cite ses sources et propose la suite.

> Projet individuel de formation et de portfolio. Toutes les données utilisées sont fictives.

## Sommaire

- [Le concept](#le-concept)
- [État actuel](#état-actuel)
- [Technologies](#technologies)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [API](#api)
- [Structure du projet](#structure-du-projet)
- [Tests](#tests)
- [Feuille de route](#feuille-de-route)
- [Limites connues](#limites-connues)

## Le concept

L'assistant s'appuiera sur deux sources :

| Source | Contenu | Ajoutée par |
| --- | --- | --- |
| **Base de connaissances** | Livres et documents sur le management, le commerce, la vente et les produits | L'administrateur, une seule fois |
| **Fichiers de l'utilisateur** | Contrats, devis, catalogues, rapports | L'employé, dans le chat |

**Exemple :** un employé envoie un devis et demande « Comment améliorer cette offre ? »

- **Réponse :** ce que dit le devis, avec la page
- **Conseil :** une méthode de vente tirée d'un livre, avec la source
- **Propositions :** « Comparer avec un autre devis », « Préparer un e-mail au client »

### Pas d'entraînement : du RAG

Le modèle n'est pas entraîné sur les documents. Ils sont **indexés** une fois, puis l'assistant y cherche les passages utiles pour chaque question (RAG, _Retrieval-Augmented Generation_). Il peut donc citer ses sources, et ajouter un livre ne demande pas de modifier le modèle.

## État actuel

| Fonctionnalité | État |
| --- | --- |
| Poser une question sur un fichier PDF ou TXT | ✅ Disponible |
| Modèles d'IA locaux, sans service payant | ✅ Disponible |
| Messages d'erreur en français | ✅ Disponible |
| Sources de la réponse | 🟡 Renvoyées par l'API, sans numéro de page et pas encore affichées |
| Base de connaissances commune | ⬜ Prévue |
| Plusieurs questions sur le même fichier | ⬜ Prévue |
| Propositions après chaque réponse | ⬜ Prévue |
| Fichiers Word (DOCX) | ⬜ Prévus |
| Projets, états des documents et traitement avec Kafka | ⬜ Prévus |

### Comment une question est traitée

```text
Fichier + question
  → vérification et sauvegarde du fichier
  → extraction du texte et découpage en chunks
  → embeddings (bge-m3) enregistrés dans PGVector
  → recherche des 5 passages les plus proches
  → réponse générée par Qwen 2.5
```

Chaque demande crée un nouveau projet : les documents ne sont jamais mélangés.

## Technologies

| Partie | Outils |
| --- | --- |
| Frontend | Next.js, TypeScript, Tailwind CSS, TanStack Query, Redux Toolkit, Axios |
| Backend | Python 3.12, FastAPI, SQLAlchemy, Alembic |
| Base de données | PostgreSQL avec PGVector (Qdrant possible) |
| IA locale | Ollama : `qwen2.5:1.5b-instruct` (texte) et `bge-m3` (embeddings) |
| Tests | Pytest, Vitest, Testing Library |

## Installation

### Prérequis

- Linux, ou Windows avec WSL (Ubuntu)
- [Miniconda](https://docs.conda.io/en/latest/miniconda.html), installé dans `~/miniconda3`
- Node.js 24.15 ou plus récent (version 24)
- Docker
- [Ollama](https://ollama.com)

### 1. Récupérer le projet

```bash
git clone https://github.com/reda-alilouch/rag-app.git
cd rag-app
```

### 2. Installer les dépendances

```bash
conda create -n rag-app python=3.12
conda activate rag-app
pip install -r backend/requirements.txt
npm install
npm install --prefix frontend
```

### 3. Configurer l'environnement

```bash
cp backend/.env.example backend/.env
echo 'NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1/' > frontend/.env
```

Dans `backend/.env`, choisissez un mot de passe pour `POSTGRES_PASSWORD`. Ne commitez jamais ce fichier.

### 4. Télécharger les modèles

```bash
ollama pull qwen2.5:1.5b-instruct
ollama pull bge-m3
```

### 5. Démarrer PostgreSQL

```bash
docker compose --env-file backend/.env up -d
```

> ⚠️ Si votre conteneur a été créé avec une ancienne version de `docker-compose.yml`, cette commande le recrée avec une base vide.

### 6. Créer les tables

```bash
cp backend/src/db_schemas/ragapp/alembic.ini.example backend/src/db_schemas/ragapp/alembic.ini
```

Dans `alembic.ini`, remplacez la ligne `sqlalchemy.url` :

```ini
sqlalchemy.url = postgresql+psycopg://postgres:MOT_DE_PASSE@localhost:5432/rag-app
```

Puis lancez la migration :

```bash
cd backend/src
PYTHONPATH=.. alembic -c db_schemas/ragapp/alembic.ini upgrade head
cd ../..
```

## Utilisation

Lancez le frontend et le backend ensemble, depuis la racine du projet :

```bash
npm run dev
```

- Application : <http://localhost:3000>
- Documentation de l'API : <http://localhost:8000/docs>

Dans l'application, cliquez sur **+** pour ajouter un fichier, écrivez votre question, puis envoyez. La première réponse peut prendre plus d'une minute, le temps de charger les modèles.

## API

| Méthode | Route | Rôle |
| --- | --- | --- |
| `GET` | `/api/v1/` | Message d'accueil |
| `POST` | `/api/v1/chat/` | **Envoyer un fichier et une question, recevoir la réponse** |
| `POST` | `/api/v1/data/upload/{project_id}` | Enregistrer un fichier |
| `POST` | `/api/v1/data/process/{project_id}` | Découper les fichiers en chunks |
| `POST` | `/api/v1/nlp/index/push/{project_id}` | Indexer les chunks |
| `GET` | `/api/v1/nlp/index/info/{project_id}` | Informations sur l'index |
| `POST` | `/api/v1/nlp/index/search/{project_id}` | Chercher des passages |
| `POST` | `/api/v1/nlp/index/answer/{project_id}` | Répondre depuis l'index |

Le frontend utilise seulement `/chat/`. Les routes `data` et `nlp` servent à tester chaque étape séparément.

```bash
curl -F "file=@contrat.pdf;type=application/pdf" \
     -F "question=Quel est le prix mensuel ?" \
     http://localhost:8000/api/v1/chat/
```

```json
{
  "project_id": 1,
  "answer": "Le prix mensuel du contrat est de 450 euros.",
  "sources": [{ "text": "Le prix mensuel est de 450 euros.", "score": 0.66 }]
}
```

## Structure du projet

```text
rag-app/
├── backend/
│   ├── main.py            Démarrage de l'API
│   ├── src/
│   │   ├── routes/        Endpoints
│   │   ├── controllers/   Logique : fichiers, découpage, RAG, chat
│   │   ├── models/        Accès à PostgreSQL
│   │   ├── db_schemas/    Tables et migrations Alembic
│   │   ├── schemas/       Formats des requêtes et des réponses
│   │   ├── stores/        LLM, base vectorielle et prompts (ar, en, fr)
│   │   ├── enums/         Constantes et messages
│   │   └── helpers/       Configuration
│   └── tests/             api, unit, integration
├── frontend/
│   ├── src/
│   │   ├── app/           Pages Next.js
│   │   ├── features/chat/ Écran du chat
│   │   ├── components/ui/ Composants réutilisables
│   │   ├── hooks/         Logique React
│   │   ├── services/      Appels à l'API
│   │   ├── lib/           Axios, Redux, TanStack Query
│   │   └── types/         Types TypeScript
│   └── tests/             unit, components
└── docker-compose.yml     PostgreSQL avec PGVector
```

## Tests

```bash
npm test                # tout
npm run test:backend    # PostgreSQL doit être démarré
npm run test:frontend
```

Ollama est simulé. Les tests du backend créent une base temporaire, puis la suppriment : vos données ne sont pas modifiées. Si PostgreSQL est arrêté, les tests qui en ont besoin sont ignorés.

## Feuille de route

### Étape 1 : le concept

1. **Base de connaissances :** un dossier de documents, un script d'indexation et des embeddings groupés pour aller plus vite
2. **Recherche dans les deux sources :** les fichiers de l'utilisateur d'abord, puis la base, avec le nom du document et la page
3. **Conversation :** plusieurs questions sur le même fichier, sans le retraiter
4. **Propositions :** 2 ou 3 questions ou actions à cliquer après chaque réponse
5. **Fichiers Word (DOCX)**

### Étape 2 : le cahier des charges du MVP

- Créer et lister des projets, et y déposer des PDF (15 Mo et 50 pages maximum)
- Suivre l'état des documents : `QUEUED`, `PROCESSING`, `READY`, `FAILED`
- Indexer en arrière-plan avec Kafka et un worker, avec reprise après une panne
- Citer les pages et dire quand l'information n'est pas dans les documents
- Ajouter `/health`, des logs structurés et un accès limité à `localhost`

**Objectifs de qualité :** sur 20 questions préparées, au moins 12 bonnes réponses sur 15, et 4 refus corrects sur 5 quand l'information est absente.

### Plus tard

OCR pour les PDF scannés, historique des conversations, tableaux de bord, agents spécialisés, comptes utilisateurs.

## Limites connues

- **Gros fichiers lents :** les embeddings sont calculés un par un. Sur un processeur sans carte graphique, comptez environ 2 secondes par chunk, donc plus de 20 minutes pour un livre.
- **Petit modèle :** Qwen 2.5 1.5B convient aux questions simples. Vérifiez toujours les réponses importantes.
- **PDF scannés refusés :** le fichier doit contenir du texte.
- **Usage local seulement :** il n'y a pas de comptes utilisateurs, et toute personne ayant accès à l'API peut lire les documents. Ne mettez pas l'application en ligne.
- **Documents :** utilisez des données fictives et des livres que vous avez le droit d'utiliser.
