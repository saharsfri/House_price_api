from fastapi import APIRouter, Request

from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    service = getattr(request.app.state, "model_service", None)
    loaded = bool(service and service.is_loaded)
    return HealthResponse(status="ok" if loaded else "degraded", model_loaded=loaded)
