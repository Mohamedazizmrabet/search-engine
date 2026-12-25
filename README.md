# Course Search Engine

A small search engine for our English course PDFs, built with the methods from the module
"Techniques d'indexation et de référencement":

- **Indexing (Chapter 2):** lexical analysis (lowercase, accents, tokenization), stop-word removal,
  normalisation with the Porter stemmer, weighting with `w = tf × idf` where `idf = log10(N / df)`,
  and an inverted file (dictionary `terms` + `postings`) stored in PostgreSQL.
- **Matching (Chapter 3, vector space model):** the query and each course are vectors of tf × idf
  weights; courses are ranked by the cosine similarity
  `SIM(d, q) = Σ(w_d · w_q) / (√Σw_d² · √Σw_q²)`.

Stack: Python (FastAPI, psycopg, pypdf, NLTK), PostgreSQL, React + Vite + Tailwind.

## 1. Start PostgreSQL

Docker Desktop must be running. Run this once:

```powershell
docker run --name course-search-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=search_engine -p 5432:5432 -d postgres:17
```

Next time, just run `docker start course-search-db`.

## 2. Create the tables and set up Python

From the repository root:

```powershell
Get-Content db\schema.sql -Raw | docker exec -i course-search-db psql -U postgres -d search_engine
Copy-Item .env.example .env
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m nltk.downloader stopwords
```

## 3. Index the PDFs

Put the English PDFs in one folder per subject: `pdfs\Eng\<subject>\<course>.pdf`.
Then build the index (it rebuilds everything each time):

```powershell
python backend\index.py
```

## 4. Start the API

```powershell
python -m uvicorn backend.main:app --reload
```

The API runs at <http://localhost:8000> (docs at <http://localhost:8000/docs>).

## 5. Start the website

In another PowerShell window:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The home page lists the courses by subject; the results page ranks
courses by cosine similarity and opens the PDF at the page where the query terms weigh the most.
