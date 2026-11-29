from fastapi import HTTPException, Request, status

from app.model_service import ModelService


def get_model_service(request: Request) -> ModelService:
    service: ModelService | None = getattr(request.app.state, "model_service", None)
    if service is None or not service.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not available. Train it with `python -m ml.train`.",
        )
    return service
