from fastapi import APIRouter

from app import __version__
from app.config import get_settings
from app.schemas.common import HealthResponse

router = APIRouter(tags=["System"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check service health",
    description="Returns a lightweight readiness response for browsers, Docker, and cloud load balancers.",
)
def health() -> HealthResponse:
    return HealthResponse(status="healthy", service=get_settings().app_name, version=__version__)
