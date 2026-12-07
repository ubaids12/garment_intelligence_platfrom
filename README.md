# Garment Intelligence Platform

An application for turning apparel customer reviews into structured product
insights. Upload a CSV of reviews to analyze garment attributes, sentiment,
feedback quality, category trends, and reviewer suitability.

> **Project status:** Development-stage application. Authentication and
> production deployment hardening are not yet included.

## What it does

- Accepts CSV uploads with a `feedback` column, including the Kaggle clothing
  reviews header `Review Text`.
- Validates and preprocesses reviews, removing blank feedback and duplicate
  records. It maps `Class Name` to `category`.
- Extracts garment attributes and semantic matches, analyzes review and
  attribute sentiment, scores feedback quality, and groups similar feedback.
- Produces structured analytics for sentiment, attributes, categories,
  complaints, and trends when date data is available.
- Persists datasets and analysis results in SQLite or PostgreSQL.
- Ranks reviewer profiles against garment testing requirements and returns
  score explanations.
- Provides a React web interface for uploads, datasets, analysis, analytics,
  and reviewer matching.

## Architecture

```mermaid
flowchart LR
    User[Brand or researcher]
    UI[React + TypeScript frontend<br/>Vite, Recharts]
    API[FastAPI routes<br/>validation and HTTP responses]
    Services[Backend services<br/>upload, analysis, persistence, matching]
    Domain[Reusable Python domain modules<br/>preprocessing, NLP, quality, analytics]
    DB[(SQLAlchemy database<br/>SQLite or PostgreSQL)]
    Profiles[(Reviewer profile CSV<br/>synthetic development seed data)]
    Seed[Application startup<br/>seed profiles if database is empty]

    User --> UI
    UI -->|HTTP / JSON| API
    API --> Services
    Services --> Domain
    Services --> DB
    Profiles --> Seed
    Seed --> DB
```

### Request and analysis flow

1. The frontend submits a CSV to `POST /upload`.
2. The API validates the file and normalizes supported column names.
3. Backend services run preprocessing and the reusable analysis modules in
   `src/`.
4. The dataset, reviews, extracted attributes, sentiment, quality scores, and
   analytics are saved through SQLAlchemy.
5. The API returns a preview and dataset identifier. The frontend uses that
   identifier to retrieve saved analysis and reports.

### Repository layout

```text
backend/
  database/       SQLAlchemy connection and ORM models
  routes/         FastAPI endpoints
  schemas/        Request and response models
  services/       Persistence, analysis orchestration, reviewer matching
src/
  analytics/      Chart-ready analytics and report generation
  data/           CSV validation and preprocessing
  matching/       Reviewer profiles, scoring, and ranking
  nlp/            Attribute extraction, sentiment, embeddings, clustering
  quality/        Feedback quality scoring
frontend/
  src/
    components/   Shared interface components
    hooks/        Data-fetching hooks
    pages/        Dashboard, upload, feedback, analytics, matching
    services/     API client
data/
  raw/            Small example CSV
  reviewers/      Synthetic reviewer profiles for development
  evaluation/     Labeled examples for semantic evaluation
tests/            Backend and analysis test suite
reports/          Project evaluation notes
```

## Technology

- **Backend:** Python, FastAPI, Pandas, SQLAlchemy, Pydantic
- **Analysis:** scikit-learn, Sentence Transformers, custom garment attribute
  and quality analysis
- **Database:** SQLite for local development; PostgreSQL-compatible databases
  (including Neon) for hosted deployments
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Axios, Recharts
- **Testing:** pytest, HTTPX, Oxlint, TypeScript/Vite production build

## Getting started

### Prerequisites

- Python 3.10 or later
- Node.js and npm compatible with the versions in `frontend/package.json`
- For PostgreSQL, a reachable PostgreSQL database and its connection URL

### 1. Start the backend

From the repository root, open PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

# Local development database; the database file is ignored by Git.
$env:DATABASE_URL = "sqlite:///./garment_intelligence.db"

uvicorn backend.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. FastAPI's interactive
documentation is at `http://127.0.0.1:8000/docs`.

The first semantic analysis may download the embedding model if it is not
already cached. Ensure the backend can access the model source on first use;
the model cache is intentionally excluded from Git.

### 2. Start the frontend

In a second PowerShell terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`. During development, Vite proxies `/api` requests
to the backend on port `8000`.

### Database and CORS configuration

The backend requires `DATABASE_URL` in its process environment. For a hosted
PostgreSQL database, set it in the deployment platform's secret/environment
configuration, for example:

```text
postgresql://<user>:<password>@<host>/<database>?sslmode=require
```

The backend normalizes PostgreSQL URLs to use the `psycopg` driver. Do not
commit database credentials or other secrets.

`GARMENT_FRONTEND_ORIGINS` optionally sets a comma-separated list of allowed
browser origins. By default, the API allows the local Vite origins
`http://localhost:5173` and `http://127.0.0.1:5173`. For a separately hosted
frontend, configure this variable with its origin. The frontend can be
configured at build time with `VITE_API_BASE_URL`; see
[`frontend/README.md`](frontend/README.md).

## CSV format

The upload endpoint accepts `.csv` files and requires review text in either a
`feedback` or `Review Text` column. The following optional columns are useful
when available:

| Information | Supported example headers |
| --- | --- |
| Garment category | `category`, `Class Name` |
| Review date | `date`, `review_date`, `created_at`, `timestamp`, `datetime` |
| Rating | `rating` (header matching is case-insensitive) |

Blank feedback rows and exact duplicate records are removed during
validation/preprocessing. The uploaded file itself is not stored; processed
records and analysis results are persisted in the database.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Confirm the API is running |
| `POST` | `/upload` | Validate, analyze, and save a CSV |
| `GET` | `/datasets` | List datasets (supports `limit` and `offset`) |
| `GET` | `/datasets/{dataset_id}` | Retrieve dataset details and analytics |
| `GET` | `/datasets/{dataset_id}/reviews` | List a dataset's reviews |
| `GET` | `/reviews/{review_id}` | Retrieve detailed review analysis |
| `GET` | `/analytics/{dataset_id}` | Retrieve dataset analytics |
| `GET` | `/reports/{dataset_id}` | Retrieve the dataset report |
| `POST` | `/matching` | Rank reviewers for garment requirements |
| `GET` | `/matching/{match_run_id}` | Retrieve saved matching results |

See `/docs` for the interactive OpenAPI specification and request/response
schemas.

## Validation and tests

Run backend tests from the repository root:

```powershell
python -m pytest -q
```

Run frontend checks from `frontend/`:

```powershell
npm run lint
npm run build
```

The included reviewer profiles are synthetic development data. Replace or
extend them with authorized profile data before using reviewer matching in a
real testing program.

## Deployment notes

- Configure `DATABASE_URL` and `GARMENT_FRONTEND_ORIGINS` through the hosting
  platform's environment settings; keep credentials out of source control.
- The application creates missing database tables at startup. A database
  migration workflow is not currently configured.
- The current API does not expose authentication or access-control endpoints.
  Add appropriate authorization and data protection before exposing uploaded
  customer feedback to production users.
- Ensure the service can load the semantic embedding model during deployment,
  or provide a pre-populated model cache.

## License

No license has been specified yet.
