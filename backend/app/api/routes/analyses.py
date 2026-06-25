import logging
import re
import uuid
from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse

from app.analysis import analyze_dataframe
from app.config import get_settings
from app.database import utc_now
from app.insights import generate_insights
from app.reporting import create_markdown_report
from app.repositories.analyses import repository
from app.schemas.analyses import AnalysisResponse, HistoryResponse
from app.schemas.common import ErrorResponse
from app.services.csv_validation import CsvValidationError, validate_csv

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analyses", tags=["Analyses"])
settings = get_settings()
ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorResponse, "description": "Empty or unusable upload"},
    413: {"model": ErrorResponse, "description": "Upload exceeds configured size limit"},
    415: {"model": ErrorResponse, "description": "Unsupported file type"},
    422: {"model": ErrorResponse, "description": "Malformed or invalid CSV"},
}


@router.post(
    "",
    response_model=AnalysisResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and analyze a CSV",
    description=(
        "Validates a comma-separated UTF-8 file, calculates its statistical profile, generates chart "
        "specifications and AI/local insights, saves the result, and returns the complete analysis."
    ),
    responses=ERROR_RESPONSES,
)
async def create_analysis(
    file: Annotated[UploadFile, File(description="UTF-8, comma-separated CSV")],
) -> dict:
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    try:
        validated = validate_csv(
            file.filename,
            content,
            max_bytes=settings.max_upload_mb * 1024 * 1024,
            max_columns=settings.max_csv_columns,
            max_rows=settings.max_csv_rows,
        )
    except CsvValidationError as exc:
        logger.warning(
            "csv_validation_failed",
            extra={"uploaded_filename": Path(file.filename or "unknown").name, "reason": str(exc)},
        )
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc

    analysis_id = uuid.uuid4().hex[:12]
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", Path(validated.filename).stem).strip("-") or "dataset"
    upload_path = settings.upload_dir / f"{analysis_id}-{safe_stem}.csv"
    upload_path.write_bytes(validated.content)
    logger.info(
        "analysis_started",
        extra={
            "analysis_id": analysis_id,
            "uploaded_filename": validated.filename,
            "rows": len(validated.dataframe),
            "columns": len(validated.dataframe.columns),
            "encoding": validated.encoding,
        },
    )
    try:
        result = analyze_dataframe(validated.dataframe)
        result.update({"id": analysis_id, "filename": validated.filename, "created_at": utc_now()})
        result["insights"] = generate_insights(validated.filename, result)
        report_path = create_markdown_report(result, settings.report_dir / f"{analysis_id}-{safe_stem}.md")
        result["report_url"] = f"/api/analyses/{analysis_id}/report"
        repository.save(analysis_id, validated.filename, result, str(report_path))
        logger.info(
            "analysis_completed",
            extra={"analysis_id": analysis_id, "chart_count": len(result["charts"])},
        )
        return result
    except Exception as exc:
        upload_path.unlink(missing_ok=True)
        logger.exception("analysis_failed", extra={"analysis_id": analysis_id})
        raise HTTPException(
            status_code=500, detail="Analysis failed. Use the request ID to inspect logs."
        ) from exc


@router.get(
    "",
    response_model=HistoryResponse,
    summary="List analysis history",
    description="Returns completed analyses newest-first with offset pagination.",
)
def history(
    limit: int = Query(20, ge=1, le=100, description="Maximum records to return"),
    offset: int = Query(0, ge=0, description="Records to skip"),
) -> HistoryResponse:
    return HistoryResponse(
        items=repository.list(limit, offset), total=repository.count(), limit=limit, offset=offset
    )


@router.get(
    "/{analysis_id}",
    response_model=AnalysisResponse,
    summary="Get one saved analysis",
    responses={404: {"model": ErrorResponse, "description": "Analysis not found"}},
)
def analysis_detail(analysis_id: str) -> dict:
    result = repository.get(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return result


@router.get(
    "/{analysis_id}/report",
    response_class=FileResponse,
    summary="Download a Markdown report",
    responses={404: {"model": ErrorResponse, "description": "Report not found"}},
)
def download_report(analysis_id: str) -> FileResponse:
    report_path = repository.report_path(analysis_id)
    if not report_path or not Path(report_path).is_file():
        raise HTTPException(status_code=404, detail="Report not found.")
    return FileResponse(report_path, media_type="text/markdown", filename=f"analysis-{analysis_id}.md")
