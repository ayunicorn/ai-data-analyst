# DataLens AI — AI Data Analyst

DataLens AI is a production-style portfolio application that turns a CSV file into an interactive data-quality review, visual analysis, executive summary, and downloadable report. It demonstrates the full path from a React interface to a FastAPI/Pandas analysis service, optional Gemini reasoning, SQLite persistence, automated tests, containers, and CI.

> Built for a junior AI/Data Engineer portfolio: the code is intentionally organized, documented, testable, and straightforward to extend.

## Recruiter snapshot

This project demonstrates more than calling an LLM: Python performs the measurable analysis, Gemini adds a guarded narrative layer, SQL persists reproducible results, and React exposes the workflow through a responsive product UI. The backend uses documented Pydantic contracts, service/repository boundaries, strict CSV validation, structured request logging, graceful AI fallback, automated tests, CI, and containerized delivery.

## What it does

- Uploads and validates CSV files up to 10 MB.
- Rejects binary content, invalid encodings/delimiters, malformed rows, duplicate or blank headers, and excessive dimensions.
- Profiles rows, columns, inferred types, uniqueness, duplicates, and memory use.
- Reports missing values and IQR-based potential outliers.
- Computes descriptive statistics and the strongest numeric correlations.
- Detects date-like columns and builds time-series views when possible.
- Produces Plotly histograms, category bars, trend lines, and a correlation heatmap.
- Selects Plotly box plots, strongest-correlation scatter plots, and missingness charts when the data supports them.
- Uses Gemini for a grounded executive summary, insights, recommendations, and follow-up questions.
- Falls back to useful deterministic insights when no Gemini key is configured.
- Stores completed analysis metadata and results in SQLite.
- Emits JSON request logs with status, latency, analysis ID, and a traceable `X-Request-ID`—never raw data.
- Exports a reusable Markdown report.

## Architecture

```mermaid
flowchart LR
    U["User"] -->|"CSV upload"| R["React + Vite"]
    R -->|"multipart/form-data"| F["FastAPI API"]
    F --> V["File validation"]
    V --> P["Pandas + NumPy analysis"]
    P --> C["Plotly chart specifications"]
    P --> G{"Gemini key available?"}
    G -->|"Yes"| AI["Gemini executive brief"]
    G -->|"No / API error"| L["Local insight engine"]
    C --> S[("SQLite history")]
    AI --> S
    L --> S
    S --> R
    F --> M["Markdown report"]
```

The browser never receives the Gemini API key. It only communicates with FastAPI; Gemini calls happen server-side.

## Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, Vite, Plotly, Lucide | Upload workflow and responsive dashboard |
| API | FastAPI, Pydantic | Typed endpoints, validation, CORS, error responses |
| Analysis | Python, Pandas, NumPy | Profiling, statistics, correlations, trends, outliers |
| AI | Google Gen AI SDK / Gemini | Grounded narrative insights and recommendations |
| Storage | SQLite + SQL | Analysis history and serialized results |
| Quality | Pytest, Ruff, ESLint | Unit/API tests and static checks |
| Delivery | Docker, Nginx, GitHub Actions | Reproducible local/cloud-ready builds |

## Quick start (without Docker)

Prerequisites: Python 3.12+, Node.js 22+, and npm.

### 1. Start the backend

From the `ai-data-analyst` folder:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

pip install -r backend/requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

The API is available at `http://localhost:8000`; interactive Swagger documentation is at `http://localhost:8000/docs`.

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Select **Try sample data** or upload a CSV of your own.

## Enable Gemini safely

Gemini is optional. The complete app works without a key using a transparent local fallback.

1. Create a Gemini API key in Google AI Studio.
2. Copy `backend/.env.example` to `backend/.env`.
3. Replace the placeholder in your local `.env`:

```dotenv
GEMINI_API_KEY=your_real_key
GEMINI_MODEL=gemini-2.0-flash
```

4. Restart FastAPI.

`backend/.env` is ignored by Git. Do not put the key in React variables, source code, screenshots, Dockerfiles, or commits. For a cloud deployment, inject `GEMINI_API_KEY` through the provider's secret manager instead of uploading `.env`.

Gemini receives only an aggregated data profile—not the raw CSV—and is instructed to return structured JSON, avoid invented context, avoid causal claims, and surface data-quality uncertainty. If the API is unavailable or its response is invalid, the backend logs the error and uses the local insight engine.

## Run with Docker

Docker Compose runs Nginx/React on port 3000 and FastAPI on the private service network:

```bash
# backend/.env is optional
docker compose up --build
```

Open `http://localhost:3000`. Stop with `docker compose down`; add `-v` only when you also want to delete the saved SQLite volume.

## Tests and quality checks

```bash
# From ai-data-analyst/
pytest
ruff check backend
ruff format --check backend

cd frontend
npm run lint
npm run build
```

GitHub Actions runs these checks for pull requests and pushes to `main`.

## API overview

| Method | Route | Description |
|---|---|---|
| `GET` | `/api/health` | Service health check |
| `POST` | `/api/analyses` | Upload and analyze one CSV |
| `GET` | `/api/analyses` | List recent analyses |
| `GET` | `/api/analyses/{id}` | Retrieve a saved result |
| `GET` | `/api/analyses/{id}/report` | Download its Markdown report |

Important limits: `.csv` extension, non-empty data, at most 10 MB and 200 columns. File names are sanitized and server-generated IDs prevent collisions.

## Project structure

```text
ai-data-analyst/
├── backend/
│   ├── app/                 # API, analysis, AI, database, reporting
│   │   ├── api/routes/      # Documented FastAPI endpoints
│   │   ├── core/            # Structured logging
│   │   ├── repositories/    # SQLite persistence boundary
│   │   ├── schemas/         # Pydantic API contracts
│   │   └── services/        # CSV validation/business services
│   ├── tests/               # Unit and API integration tests
│   ├── uploads/             # Runtime only; ignored
│   ├── reports/             # Runtime only; ignored
│   ├── .env.example
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/              # Browser demo dataset
│   ├── src/                 # React app, API client, styling
│   ├── package.json
│   └── Dockerfile
├── data/sample/             # Synthetic GitHub-safe dataset
├── docs/                    # Architecture, API, and demo guides
├── SECURITY.md
├── CONTRIBUTING.md
├── .github/workflows/ci.yml
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Demo screenshots

Add polished screenshots here after running the project locally:

| Upload experience | Analysis dashboard |
|---|---|
| `docs/screenshots/upload.png` | `docs/screenshots/dashboard.png` |

Suggested captures: desktop upload state, executive summary, visualizations tab, data-quality table, and a mobile viewport. Keep real customer data and API keys out of screenshots.

## Resume bullet points

- Built a full-stack AI data-analysis platform with React, FastAPI, Pandas, NumPy, Plotly, and SQLite, converting uploaded CSV files into interactive quality audits and executive reports.
- Integrated Gemini through a secure server-side structured-output workflow with graceful deterministic fallback, data minimization, and secret-based configuration.
- Implemented automated type/date inference, descriptive statistics, correlation analysis, IQR outlier detection, trend charts, and downloadable Markdown reporting.
- Containerized the React/Nginx and FastAPI services and added Pytest, Ruff, ESLint, and GitHub Actions for repeatable CI validation.

## Future improvements

- Stream large files with Polars/DuckDB instead of keeping the full upload in memory.
- Add XLSX, Parquet, database, and cloud-object-storage connectors.
- Introduce user authentication and tenant-scoped encrypted storage.
- Add an AI chat experience grounded in the analyzed dataframe.
- Let users select chart dimensions and export charts as PNG/PDF.
- Persist jobs and run analysis asynchronously with Redis/Celery.
- Add schema contracts, PII detection/redaction, and configurable retention.
- Deploy with managed Postgres, object storage, observability, and infrastructure as code.

## Responsible use

Outliers are statistical candidates, not guaranteed errors. Correlation does not imply causation. AI-generated summaries can be incomplete, so validate recommendations with domain experts before making business decisions.

For responsible disclosure and deployment hardening, see [SECURITY.md](SECURITY.md). Contributions are welcome through the workflow in [CONTRIBUTING.md](CONTRIBUTING.md). Detailed endpoint behavior is documented in [docs/api.md](docs/api.md).

## License

MIT — suitable for learning and portfolio use.
