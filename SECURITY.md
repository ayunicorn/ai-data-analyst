# Security policy

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability. Send a private report to the repository owner through GitHub's **Report a vulnerability** feature. Include the affected route or component, reproduction steps, impact, and any suggested mitigation. Do not include real API keys or sensitive datasets.

This portfolio project does not currently promise a fixed response SLA, but reports should be acknowledged as soon as practical.

## Secret management

- Gemini credentials belong only in `backend/.env` for local development or a cloud secret manager in deployment.
- `.env`, `*.env`, databases, logs, uploads, generated reports, caches, and build artifacts are ignored by Git.
- `backend/.env.example` contains placeholders only and is safe to commit.
- The frontend must never receive `GEMINI_API_KEY`; browser requests terminate at FastAPI.
- If a key is accidentally committed, revoke it immediately, create a replacement, and remove it from Git history.

Before each push, run:

```bash
git diff --cached
git grep -n -E 'AIza[0-9A-Za-z_-]{20,}|GEMINI_API_KEY=.{8,}' -- . ':!backend/.env.example'
```

## Upload security

The API rejects unsupported extensions, oversized payloads, binary/NUL content, non-UTF-8 text, non-comma delimiters, malformed rows, empty headers, duplicate headers, excessive rows/columns, and datasets with no usable values. File names are reduced to a base name and stored with a server-generated ID.

Uploaded content is still untrusted. A public deployment should additionally add authentication, rate limiting, malware scanning, encryption at rest, automatic retention/deletion, isolated object storage, and per-user authorization.

## Supported versions

Only the latest commit on the default branch is maintained for this portfolio project.
