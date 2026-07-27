from datetime import datetime

from pydantic import BaseModel, Field


class WaterLevelCreate(BaseModel):
    station_id: int
    time: datetime
    value: float
    quality: str = "GOOD"


class WaterLevelRead(BaseModel):
    id: int
    station_id: int
    time: datetime
    value: float
    quality: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DischargeCreate(BaseModel):
    station_id: int
    time: datetime
    value: float
    quality: str = "GOOD"


class DischargeRead(BaseModel):
    id: int
    station_id: int
    time: datetime
    value: float
    quality: str
    created_at: datetime

    model_config = {"from_attributes": True}


class RainfallCreate(BaseModel):
    station_id: int
    time: datetime
    value: float
    interval: str = "1H"
    quality: str = "GOOD"


class RainfallRead(BaseModel):
    id: int
    station_id: int
    time: datetime
    value: float
    interval: str
    quality: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ImportResult(BaseModel):
    total: int = 0
    imported: int = 0
    skipped: int = 0
    errors: list[str] = []


class QualityReport(BaseModel):
    total: int
    good: int
    suspicious: int
    bad: int
    missing: int
    interpolated: int
