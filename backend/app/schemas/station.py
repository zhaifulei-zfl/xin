from datetime import datetime

from pydantic import BaseModel, Field


class StationCreate(BaseModel):
    code: str = Field(..., max_length=32, examples=["SW001"])
    name: str = Field(..., max_length=128, examples=["王家坝水文站"])
    type: str = Field(..., examples=["HYDROLOGIC"])
    river: str | None = Field(None, max_length=128)
    basin: str | None = Field(None, max_length=128)
    longitude: float = Field(..., ge=-180, le=180)
    latitude: float = Field(..., ge=-90, le=90)
    elevation: float | None = None
    is_active: bool = True


class StationUpdate(BaseModel):
    name: str | None = None
    type: str | None = None
    river: str | None = None
    basin: str | None = None
    longitude: float | None = None
    latitude: float | None = None
    elevation: float | None = None
    is_active: bool | None = None


class StationRead(BaseModel):
    id: int
    code: str
    name: str
    type: str
    river: str | None
    basin: str | None
    longitude: float
    latitude: float
    elevation: float | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
