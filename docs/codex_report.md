# Codex foundation work report

## Scope and specification

The English specification was found at `docs/requirements_specification_EN.docx`. The user asked that requirement files not be changed; this work did not edit either that document or `docs/cahier_des_charges_FR.docx`. Both documents already appeared as modified in `git status` before work began, so those pre-existing modifications were preserved. The diagrams are embedded in the Word files; this repository did not contain a PlantUML source file.

The branch `small-version` was already checked out when work began, so work continued there. Git reported existing staged deletions and renames from an earlier repository reshuffle before any edits in this turn. Those staged changes were left as found. The `.git` directory is read-only in this workspace; a `git mv` attempt failed when Git could not create `.git/index.lock`. The PDF extractor was moved on disk to `backend/pdf_extract.py`; the index could not be updated for that move here.

## Files created or updated

- `.env.example` — added root-level PostgreSQL settings matching the documented Docker command. Local `.env` files were left in place and are ignored.
- `.gitignore` — updated to ignore environment files, Python virtual environments and caches, frontend dependencies/build output, PDFs, and the old generated `index.json` artifact.
- `README.md` — replaced obsolete run guidance with copy-paste PowerShell steps for Docker, schema setup, Python, NLTK, indexing, FastAPI, and Vite.
- `db/schema.sql` — retained the existing five-table schema (`subjects`, `courses`, `terms`, `postings`, and `chunks`) with pgvector extension and `vector(384)`; it was not rewritten.
- `backend/requirements.txt` — retained and simplified dependencies to FastAPI/Uvicorn, psycopg, dotenv, pypdf, and NLTK. Embedding-model dependency is omitted while embeddings are only a TODO stub.
- `backend/db.py` — replaced the prior helper so it loads root `.env`, opens psycopg dictionary-row connections, and includes a small SQL execution helper.
- `backend/pdf_extract.py` — moved the pypdf extraction helper and kept page-by-page extraction plus the `has_text` helper.
- `backend/preprocessing.py` — kept and cleaned the shared English pipeline: lowercase, NFKD normalization/accent mark removal, tokenization, NLTK English stopwords, one-character filtering, and Porter stemming.
- `backend/tfidf.py` — kept and cleaned term-frequency, document-frequency, `log10(N/df)` IDF, and TF-IDF helpers. This is a shared foundation helper, not search ranking.
- `backend/vectors.py` — replaced the former live embedding model code with `embed_text` and `embed_query` signatures, dimensions, docstrings, and TODO errors.
- `backend/index.py` — replaced the previous full indexing logic with a simple PDF lister for `pdfs/<subject>/` and TODOs for indexing/database work.
- `backend/main.py` — replaced previous DB-backed endpoints with FastAPI sample routes, CORS for `http://localhost:5173`, and example JSON matching `docs/api.md`.
- `docs/api.md` — added method, path, parameters, and response examples for search, subjects, courses, and PDF serving.
- `docs/codex_report.md` — this report.
- `frontend/package.json` and `frontend/package-lock.json` — reduced to React, React DOM, React Router, Vite, and Tailwind with a `dev` script.
- `frontend/index.html`, `frontend/vite.config.js`, `frontend/src/main.jsx`, `frontend/src/App.jsx`, and `frontend/src/index.css` — replaced the starter TypeScript shell with a small JavaScript Vite app, Tailwind plugin, and React Router setup.
- `frontend/src/pages/Home.jsx` and `frontend/src/pages/Results.jsx` — added intentionally empty routed page components.
- `frontend/src/api.js` — added fetch helpers for search, subjects, courses, and course PDF URLs.

## Existing files removed from the working tree

- `backend/config.py`, `backend/courses.py`, and `backend/search.py` — old runtime config, course database queries, and search/scoring implementation removed so future work starts from the agreed stubs and does not duplicate the new tasks.
- `backend/.env.example` and `frontend/.env.example` — removed duplicate per-service examples in favor of the single root `.env.example`.
- `frontend/.gitignore` — removed duplicate ignore file; root `.gitignore` owns shared ignores.
- Old frontend TypeScript starter files: `frontend/src/App.tsx`, `frontend/src/api.ts`, `frontend/src/main.tsx`, `frontend/src/pages/HomePage.tsx`, and `frontend/src/pages/SearchPage.tsx` — replaced by the JavaScript foundation files above.
- `frontend/src/pages/AdminPage.tsx` — removed because the requirements exclude admin pages.
- `frontend/tsconfig.json`, `frontend/tsconfig.app.json`, `frontend/tsconfig.node.json`, and `frontend/.oxlintrc.json` — removed because the new frontend is plain JavaScript and has no lint/build pipeline requirement.
- `frontend/public/favicon.svg` — removed starter branding asset.
- `.pytest_cache/` — removed generated cache.
- No root `tests/` folder, old JSON index, or sample `.txt` files existed in the working tree when inspected. The prior `search/tests/` folder had already been deleted in the staged changes present at the start of this work.

## Existing code mapping

- `backend/pdf_reader.py` → `backend/pdf_extract.py` (pypdf text extraction retained).
- `backend/preprocessing.py` → same location, cleaned (English preprocessing retained).
- `backend/tfidf.py` → same location, cleaned (TF/DF/IDF helpers retained).
- `db/schema.sql` → same location (five-table schema retained).
- The old `backend/vectors.py` implementation was replaced with a model-independent stub.
- The old `backend/index.py` indexing logic and `backend/search.py` scoring implementation were removed from the foundation as requested; they are future student work.
- `web/` starter files had already been renamed to `frontend/` in staged changes before this work began. The TypeScript starter source was replaced with the plain JavaScript files listed above.

## Stub handoff

- `backend/index.py`: discovers subject folders and PDFs only; TODO for extracting each PDF, preprocessing text, maintaining `subjects/courses/terms/postings/chunks`, computing TF/DF, embedding page chunks, handling invalid/scanned PDFs, repeatable rebuilds, and summary counts.
- `backend/vectors.py`: declares `EMBEDDING_DIMENSIONS = 384`, `embed_text`, and `embed_query`; TODO to select and implement a local embedding model compatible with pgvector.
- `backend/main.py`: returns fixed sample subjects, courses, and search results; PDF serving selects a local example PDF. TODO to read database records, filter courses, implement actual search integration, resolve the requested course ID, and return correct errors.
- `frontend/src/pages/Home.jsx` and `frontend/src/pages/Results.jsx`: empty route components. TODO for the student interface and UI behavior.
- `frontend/src/api.js`: working HTTP helper signatures against the sample API contract; the frontend owner can connect these to page behavior.

## Student ownership and work order

### Person 1 — Safi Hanafi: indexing and database

Own `backend/index.py`, `backend/vectors.py`, and database write logic using `backend/db.py` and `db/schema.sql`. First implement PDF discovery, extraction via `backend/pdf_extract.py`, and preprocessing via `backend/preprocessing.py`; next create/update subject/course records and calculate/store terms, TF, and DF in `terms` and `postings`; then split each PDF page into `chunks`, implement the 384-value embedding functions, and store embeddings. Finish with invalid/scanned PDF handling and repeatable indexing summaries. Existing schema and preprocessing/TF-IDF helpers are ready to use.

### Person 2 — Makrem Riahi: FastAPI search and data endpoints

Own `backend/main.py` and the backend query/search code they add. First connect `GET /subjects`, `GET /courses`, and `GET /courses/{course_id}/pdf` to PostgreSQL and the PDF folder. Then implement `/search`: preprocess the query using Person 1's shared pipeline, calculate TF-IDF scores and pgvector cosine similarities, combine and rank scores, and return the relevant page. Keep the JSON shape in `docs/api.md`, and coordinate with Person 1 on the stored course and chunk fields. Sample routes and CORS are already in place.

### Person 3 — Mohamed Aziz Mrabet: React front-end

Own `frontend/src/pages/Home.jsx`, `frontend/src/pages/Results.jsx`, and the frontend app shell/API usage as needed. First build the home search and subject/course browsing flows; then build ranked result cards with subject, page, score, no-results feedback, and PDF links. Use `frontend/src/api.js` functions and the response contract in `docs/api.md`. React Router, Vite, Tailwind, and the API helper are already configured; no authentication or admin page is required.

## Commands and foundation checks

From the repository root in PowerShell:

1. Start PostgreSQL with pgvector: `docker run --name mini-search-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=search_engine -p 5432:5432 -d pgvector/pgvector:pg16` (or `docker start mini-search-db` if it already exists).
2. Apply the schema: `Get-Content db\schema.sql -Raw | docker exec -i mini-search-db psql -U postgres -d search_engine`.
3. Copy `.env.example` to `.env`: `Copy-Item .env.example .env`.
4. Create and activate Python environment: `py -m venv venv`, then `.\venv\Scripts\Activate.ps1`.
5. Install Python requirements: `python -m pip install -r backend\requirements.txt`.
6. Download English stopwords: `python -m nltk.downloader stopwords`.
7. Place PDFs in `pdfs\<subject>\` and run `python backend\index.py`; current stub should list found PDFs.
8. Start the API: `python -m uvicorn backend.main:app --reload`. Check `http://localhost:8000/docs` and sample routes.
9. In a second terminal, run `cd frontend`, `npm install`, and `npm run dev`. Check `http://localhost:5173` for the two empty routes.

I did not run tests or add tests. The initial `small-version` branch and pre-existing staged changes are preserved.

## Follow-up implementation from the next request

The indexer is no longer a listing-only stub. `backend/index.py` now reads `pdfs/<subject>/*.pdf`, skips invalid or text-empty files, applies the shared English preprocessing, and rebuilds `subjects`, `courses`, `terms`, and `postings`. It does not write the `chunks` table or create vectors. Each run rebuilds the lexical index from the PDF folder, so PDFs are the source of truth.

`backend/main.py` now reads subjects and courses from PostgreSQL, serves the stored course PDF path, and performs TF-IDF lexical search. The result page number is estimated by counting query term matches in extracted PDF pages. It is not vector ranking, and it can be absent if a PDF page cannot be read. `docs/api.md` reflects the current JSON responses.

The frontend now has a simple black-and-white interface: a shared search field and subject selector, a browsable/filterable course list, result cards, no-results messages, and PDF links. Home and Results are functional routes rather than empty stubs.

Updated handoff: Person 1 can review the working lexical indexer and database schema, then decide whether to add vectors later; Person 2 can review and extend the real API and lexical ranking if needed; Person 3 can polish the working Home/Results interface. No vector implementation was added. No French PDF was present in `pdfs/`, so no translation was performed; the current English preprocessing expects French material to be translated before indexing.

### Additional code and front-end verification

The populated PDF folder contains 14 PDFs; `backend/index.py` discovers all 14 subject-folder files. Python modules compile successfully. The React application builds successfully with `npm run build`. The FastAPI app imports successfully, but its local server could not be reached in this workspace; PostgreSQL/Docker is also unavailable, so database endpoints and indexing could not be exercised here.
