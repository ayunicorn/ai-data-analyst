# Contributing

Thanks for improving DataLens AI. Small, focused pull requests are easiest to review.

## Development setup

1. Fork and clone the repository.
2. Create a branch such as `feature/parquet-upload` or `fix/date-inference`.
3. Follow the local setup in `README.md`.
4. Keep credentials in `backend/.env`; never commit that file.
5. Add or update tests with behavior changes.

## Quality checks

Run these from the project root before opening a pull request:

```bash
pytest
ruff check backend
ruff format --check backend

cd frontend
npm run lint
npm run build
```

## Code conventions

- Keep routes thin; put parsing and business rules in services.
- Keep SQLite operations parameterized and behind the repository boundary.
- Return documented Pydantic response models from new endpoints.
- Emit structured log events without raw datasets, credentials, or personal data.
- Prefer small React components with explicit empty, loading, success, and error states.
- Use synthetic data in tests, screenshots, and examples.

## Pull requests

Explain the problem, the chosen approach, how it was tested, and any UI/API screenshots or compatibility notes. CI must pass. By contributing, you agree that your work is licensed under the MIT License.
