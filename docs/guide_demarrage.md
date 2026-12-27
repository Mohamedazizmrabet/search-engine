# Guide de démarrage après clonage

Ce guide démarre le moteur de recherche localement sous Windows avec PowerShell. Il concerne l’installation et l’exécution du projet ; il est séparé du cahier des charges.

## English

### Requirements

- Git
- Python 3.10 or newer
- Node.js and npm
- Docker Desktop, running
- PowerShell

### 1. Clone the repository and enter its folder

```powershell
git clone https://github.com/Mohamedazizmrabet/search-engine.git
cd search-engine
```

If you already cloned it, open PowerShell in the repository folder instead.

### 2. Start PostgreSQL

Run this once to create the PostgreSQL 17 container:

```powershell
docker run --name course-search-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=search_engine -p 5432:5432 -d postgres:17
```

On later launches, start the existing container:

```powershell
docker start course-search-db
```

If Docker reports that the name is already in use, use `docker start course-search-db`.

### 3. Create the database tables

Run from the repository root:

```powershell
Get-Content db\schema.sql -Raw | docker exec -i course-search-db psql -U postgres -d search_engine
```

### 4. Set up Python

```powershell
Copy-Item .env.example .env
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m nltk.downloader stopwords
```

If PowerShell blocks virtual environment activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate it again in that same window.

### 5. Build the course index

The indexer reads English PDFs from `pdfs\Eng\<subject>\*.pdf`. The `pdfs` folder is excluded from Git, so add the course PDFs you are authorized to use after cloning. The subject folder name is used as the subject name.

```powershell
python backend\index.py
```

Indexing rebuilds the database index. It skips unreadable PDFs and PDFs with no extractable text. If there are no PDFs yet, it reports that there is nothing to index.

### 6. Start the API

Keep this PowerShell window open:

```powershell
python -m uvicorn backend.main:app --reload
```

The API is at <http://localhost:8000>; interactive API documentation is at <http://localhost:8000/docs>.

### 7. Start the website

Open a second PowerShell window in the repository folder:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173> in your browser. Keep both the API and Vite windows running while using the site.

### Shut down

Stop the API and Vite with `Ctrl+C` in their respective windows. Stop PostgreSQL with:

```powershell
docker stop course-search-db
```

For the next session, start PostgreSQL with `docker start course-search-db`, activate the Python environment, then launch the API and website again.

## Français

### Prérequis

- Git
- Python 3.10 ou version ultérieure
- Node.js et npm
- Docker Desktop en cours d’exécution
- PowerShell

### 1. Cloner le dépôt et ouvrir son dossier

```powershell
git clone https://github.com/Mohamedazizmrabet/search-engine.git
cd search-engine
```

Si le dépôt est déjà cloné, ouvrez PowerShell dans le dossier du projet.

### 2. Démarrer PostgreSQL

Exécutez cette commande une seule fois pour créer le conteneur PostgreSQL 17 :

```powershell
docker run --name course-search-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=search_engine -p 5432:5432 -d postgres:17
```

Lors des lancements suivants, démarrez le conteneur existant :

```powershell
docker start course-search-db
```

Si Docker indique que ce nom est déjà utilisé, exécutez `docker start course-search-db`.

### 3. Créer les tables de la base

Exécutez cette commande depuis la racine du dépôt :

```powershell
Get-Content db\schema.sql -Raw | docker exec -i course-search-db psql -U postgres -d search_engine
```

### 4. Préparer Python

```powershell
Copy-Item .env.example .env
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m nltk.downloader stopwords
```

Si PowerShell bloque l’activation de l’environnement virtuel, exécutez `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, puis relancez l’activation dans cette même fenêtre.

### 5. Construire l’index des cours

Le script lit les PDF en anglais dans `pdfs\Eng\<matière>\*.pdf`. Le dossier `pdfs` est exclu de Git ; après le clonage, ajoutez les PDF de cours que vous êtes autorisé à utiliser. Le nom du sous-dossier devient le nom de la matière.

```powershell
python backend\index.py
```

L’indexation reconstruit l’index de la base. Les PDF illisibles ou sans texte extractible sont ignorés. Sans PDF, le script indique qu’il n’y a rien à indexer.

### 6. Démarrer l’API

Gardez cette fenêtre PowerShell ouverte :

```powershell
python -m uvicorn backend.main:app --reload
```

L’API est accessible sur <http://localhost:8000> et sa documentation interactive sur <http://localhost:8000/docs>.

### 7. Démarrer le site

Ouvrez une deuxième fenêtre PowerShell dans le dossier du dépôt :

```powershell
cd frontend
npm install
npm run dev
```

Ouvrez <http://localhost:5173> dans le navigateur. Gardez les fenêtres de l’API et de Vite ouvertes pendant l’utilisation.

### Arrêter le projet

Arrêtez l’API et Vite avec `Ctrl+C` dans leurs fenêtres respectives. Arrêtez PostgreSQL avec :

```powershell
docker stop course-search-db
```

Lors de la prochaine session, démarrez PostgreSQL avec `docker start course-search-db`, activez l’environnement Python, puis relancez l’API et le site.
