from datetime import datetime

from pydantic import BaseModel, Field


class ModelInfo(BaseModel):
    name: str
    display_name: str
    description: str


class ForecastRunRequest(BaseModel):
    station_id: int
    model_name: str = "xinanjiang"
    lead_time: int = Field(default=24, ge=1, le=168)


class ForecastRead(BaseModel):
    id: int
    station_id: int
    model_name: str
    forecast_time: datetime
    target_time: datetime
    lead_time: int
    predicted_value: float
    predicted_type: str
    confidence_lower: float | None
    confidence_upper: float | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ForecastCompareRequest(BaseModel):
    station_id: int
    start_time: datetime
    end_time: datetime
    predicted_type: str = "WATER_LEVEL"
