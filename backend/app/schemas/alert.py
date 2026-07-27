from datetime import datetime

from pydantic import BaseModel, Field


class AlertRuleCreate(BaseModel):
    station_id: int
    alert_type: str = "WATER_LEVEL"
    alert_level: str = "BLUE"
    threshold_value: float
    comparison: str = ">"
    message_template: str = "{station_name} {alert_type} 达到 {actual_value}，超过预警阈值 {threshold_value}"


class AlertRuleRead(BaseModel):
    id: int
    station_id: int
    alert_type: str
    alert_level: str
    threshold_value: float
    comparison: str
    message_template: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertRead(BaseModel):
    id: int
    station_id: int
    forecast_id: int | None
    alert_level: str
    alert_type: str
    threshold_value: float
    actual_value: float
    message: str
    is_resolved: bool
    created_at: datetime
    resolved_at: datetime | None

    model_config = {"from_attributes": True}
