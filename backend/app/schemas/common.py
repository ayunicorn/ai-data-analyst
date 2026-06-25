from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(examples=["healthy"])
    service: str
    version: str


class ErrorResponse(BaseModel):
    detail: str
    request_id: str | None = None
