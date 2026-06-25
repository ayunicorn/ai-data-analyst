from pathlib import Path

import pytest


@pytest.fixture
def client(tmp_path: Path):
    from app.config import get_settings
    from fastapi.testclient import TestClient

    settings = get_settings()
    settings.database_url = f"sqlite:///{tmp_path / 'test.db'}"
    settings.upload_dir = tmp_path / "uploads"
    settings.report_dir = tmp_path / "reports"
    settings.gemini_api_key = None
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
