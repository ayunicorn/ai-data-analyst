from typing import Any

from app import database


class AnalysisRepository:
    """Small repository boundary around parameterized SQLite operations."""

    def initialize(self) -> None:
        database.initialize_database()

    def save(self, analysis_id: str, filename: str, result: dict[str, Any], report_path: str) -> None:
        database.save_analysis(analysis_id, filename, result, report_path)

    def get(self, analysis_id: str) -> dict[str, Any] | None:
        return database.get_analysis(analysis_id)

    def report_path(self, analysis_id: str) -> str | None:
        return database.get_report_path(analysis_id)

    def list(self, limit: int, offset: int = 0) -> list[dict[str, Any]]:
        return database.list_analyses(limit, offset)

    def count(self) -> int:
        return database.count_analyses()


repository = AnalysisRepository()
