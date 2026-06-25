# Architecture notes

## Request lifecycle

1. React sends a CSV as multipart form data.
2. FastAPI verifies the extension, byte size, parseability, row presence, and column count.
3. Pandas infers date-like fields and builds a compact statistical profile.
4. NumPy/Pandas calculate descriptive statistics, correlations, and IQR outlier bounds.
5. The backend creates browser-ready Plotly JSON; chart rendering remains client-side.
6. Gemini receives the aggregate profile when configured. Raw records are not included in its prompt.
7. SQLite stores the complete JSON result and report location through parameterized SQL.
8. React renders the response immediately and can reopen it later from history.

## Backend boundaries

```text
app/
├── api/routes/          # HTTP parsing, status codes, OpenAPI metadata
├── core/                # JSON logging and cross-cutting configuration
├── repositories/        # SQLite persistence adapter
├── schemas/             # Stable Pydantic request/response contracts
├── services/            # CSV validation and domain workflows
├── analysis.py          # Pandas/NumPy statistical engine
├── insights.py          # Gemini integration and deterministic fallback
└── reporting.py         # Markdown export
```

Routes stay thin: validation rules can be unit-tested without FastAPI, and storage can be replaced without changing the statistical engine.

## Design decisions

- **Synchronous jobs:** simplest for a portfolio-sized 10 MB limit. Production-scale workloads should move to a queue.
- **SQLite:** zero-configuration persistence that visibly demonstrates SQL. Postgres is a natural deployment upgrade.
- **Plotly JSON:** keeps chart selection in Python while retaining interactive rendering in React.
- **Optional AI:** reviewers can run the project immediately without first acquiring an external credential.
- **Aggregated prompt:** reduces data exposure and token usage while keeping the AI narrative grounded.

## Security boundary

The Gemini key is read only by FastAPI from environment configuration. Upload and report directories, logs, database files, caches, and `.env` files are excluded from Git. Uploaded file names are reduced to a base name and output paths use server-generated analysis IDs.
