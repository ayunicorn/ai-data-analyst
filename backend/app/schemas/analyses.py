from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HistoryItem(BaseModel):
    id: str
    filename: str
    created_at: str
    row_count: int
    column_count: int
    status: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class AnalysisResponse(BaseModel):
    """Flexible chart/stat payload with stable top-level API fields."""

    model_config = ConfigDict(extra="allow")

    id: str
    filename: str
    created_at: str
    overview: dict[str, Any]
    columns: list[dict[str, Any]]
    missing_values: list[dict[str, Any]]
    statistics: list[dict[str, Any]]
    correlations: list[dict[str, Any]]
    outliers: list[dict[str, Any]]
    charts: list[dict[str, Any]]
    insights: dict[str, Any]
    report_url: str = Field(description="Relative URL for the generated Markdown report")
