from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

# API uses snake_case names; the model was trained on the dataset's original column names.
FEATURE_MAP: dict[str, str] = {
    "med_inc": "MedInc",
    "house_age": "HouseAge",
    "ave_rooms": "AveRooms",
    "ave_bedrms": "AveBedrms",
    "population": "Population",
    "ave_occup": "AveOccup",
    "latitude": "Latitude",
    "longitude": "Longitude",
}

EXAMPLE_HOUSE = {
    "med_inc": 8.3252,
    "house_age": 41,
    "ave_rooms": 6.98,
    "ave_bedrms": 1.02,
    "population": 322,
    "ave_occup": 2.56,
    "latitude": 37.88,
    "longitude": -122.23,
}


class HouseFeatures(BaseModel):
    med_inc: float = Field(..., gt=0, le=20, description="Median income of the block (in $10,000s)")
    house_age: float = Field(..., ge=0, le=100, description="Median house age (years)")
    ave_rooms: float = Field(..., gt=0, le=200, description="Average rooms per household")
    ave_bedrms: float = Field(..., gt=0, le=50, description="Average bedrooms per household")
    population: float = Field(..., gt=0, le=50_000, description="Block population")
    ave_occup: float = Field(..., gt=0, le=1_500, description="Average household members")
    latitude: float = Field(..., ge=32.0, le=42.5, description="Latitude (California)")
    longitude: float = Field(..., ge=-124.5, le=-114.0, description="Longitude (California)")

    model_config = ConfigDict(json_schema_extra={"examples": [EXAMPLE_HOUSE]})

    @model_validator(mode="after")
    def bedrooms_not_more_than_rooms(self) -> "HouseFeatures":
        if self.ave_bedrms > self.ave_rooms:
            raise ValueError("ave_bedrms cannot be greater than ave_rooms")
        return self

    def to_model_row(self) -> dict[str, float]:
        return {FEATURE_MAP[key]: value for key, value in self.model_dump().items()}


class PredictionResponse(BaseModel):
    predicted_value: float = Field(..., description="Raw model output (units of $100,000)")
    predicted_price_usd: float = Field(..., description="Estimated median house value in USD")
    model_version: str

    model_config = ConfigDict(protected_namespaces=())


class BatchPredictionRequest(BaseModel):
    houses: list[HouseFeatures] = Field(..., min_length=1)


class BatchPredictionResponse(BaseModel):
    predictions: list[PredictionResponse]
    count: int


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool

    model_config = ConfigDict(protected_namespaces=())


class ModelInfoResponse(BaseModel):
    model_version: str
    algorithm: str
    trained_at: str
    features: list[str]
    metrics: dict[str, float]
    extra: dict[str, Any] = {}

    model_config = ConfigDict(protected_namespaces=())
