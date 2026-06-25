# API guide

FastAPI generates interactive OpenAPI documentation at `/docs` and alternative ReDoc documentation at `/redoc`.

## Analyze a CSV

```http
POST /api/analyses
Content-Type: multipart/form-data
```

The `file` field must contain a non-empty, UTF-8, comma-separated `.csv` file. Defaults limit uploads to 10 MB, 250,000 rows, and 200 uniquely named columns. A successful response is `201 Created` and includes the data profile, charts, insights, and `report_url`.

Common error statuses:

- `400`: empty upload or no usable data
- `413`: file exceeds the byte limit
- `415`: extension is not `.csv`
- `422`: encoding, delimiter, header, row, or column validation failed
- `500`: analysis failed unexpectedly; use `X-Request-ID` to locate the structured log entry

## Analysis history

```http
GET /api/analyses?limit=20&offset=0
GET /api/analyses/{analysis_id}
GET /api/analyses/{analysis_id}/report
```

History is newest-first. `limit` accepts 1–100 and responses include `total`, `limit`, and `offset` for pagination.

## Health

```http
GET /api/health
```

Returns service name, version, and readiness status. Every API response includes `X-Request-ID`.
