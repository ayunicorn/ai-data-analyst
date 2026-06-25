import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.config import get_settings


def _database_path() -> Path:
    url = get_settings().database_url
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        raise ValueError("Only SQLite database URLs are supported")
    return Path(url.removeprefix(prefix))


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    path = _database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def initialize_database() -> None:
    with connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL,
                row_count INTEGER NOT NULL,
                column_count INTEGER NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT NOT NULL,
                report_path TEXT
            )
            """
        )


def save_analysis(analysis_id: str, filename: str, result: dict[str, Any], report_path: str) -> None:
    overview = result["overview"]
    with connection() as conn:
        conn.execute(
            """
            INSERT INTO analyses
                (id, filename, created_at, row_count, column_count, status, result_json, report_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis_id,
                filename,
                result["created_at"],
                overview["rows"],
                overview["columns"],
                "completed",
                json.dumps(result, allow_nan=False),
                report_path,
            ),
        )


def get_analysis(analysis_id: str) -> dict[str, Any] | None:
    with connection() as conn:
        row = conn.execute("SELECT result_json FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    return json.loads(row["result_json"]) if row else None


def get_report_path(analysis_id: str) -> str | None:
    with connection() as conn:
        row = conn.execute("SELECT report_path FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    return row["report_path"] if row else None


def list_analyses(limit: int = 20, offset: int = 0) -> list[dict[str, Any]]:
    with connection() as conn:
        rows = conn.execute(
            """
            SELECT id, filename, created_at, row_count, column_count, status
            FROM analyses ORDER BY created_at DESC LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


def count_analyses() -> int:
    with connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM analyses").fetchone()
    return int(row["count"])


def utc_now() -> str:
    return datetime.now(UTC).isoformat()
