from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.config import Settings, get_settings
from app.dependencies import get_model_service
from app.model_service import ModelService
from app.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    HouseFeatures,
    ModelInfoResponse,
    PredictionResponse,
)

router = APIRouter(tags=["prediction"])

ServiceDep = Annotated[ModelService, Depends(get_model_service)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


def _to_response(value: float, service: ModelService) -> PredictionResponse:
    return PredictionResponse(
        predicted_value=round(value, 4),
        predicted_price_usd=service.to_usd(value),
        model_version=service.version,
    )


@router.post("/predict", response_model=PredictionResponse)
def predict(house: HouseFeatures, service: ServiceDep) -> PredictionResponse:
    [value] = service.predict([house.to_model_row()])
    return _to_response(value, service)


@router.post("/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(
    request: BatchPredictionRequest, service: ServiceDep, settings: SettingsDep
) -> BatchPredictionResponse:
    if len(request.houses) > settings.max_batch_size:
        raise HTTPException(
            status_code=422,
            detail=f"Batch size must be <= {settings.max_batch_size}",
        )
    values = service.predict([h.to_model_row() for h in request.houses])
    predictions = [_to_response(v, service) for v in values]
    return BatchPredictionResponse(predictions=predictions, count=len(predictions))


@router.get("/model/info", response_model=ModelInfoResponse)
def model_info(service: ServiceDep) -> ModelInfoResponse:
    meta = service.metadata
    return ModelInfoResponse(
        model_version=service.version,
        algorithm=meta.get("algorithm", "unknown"),
        trained_at=meta.get("trained_at", "unknown"),
        features=meta.get("features", []),
        metrics=meta.get("metrics", {}),
        extra={"sklearn_version": meta.get("sklearn_version")},
    )
