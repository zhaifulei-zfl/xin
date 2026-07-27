# Station schemas
from app.schemas.station import (
    StationCreate,
    StationRead,
    StationUpdate,
)

# Observation schemas
from app.schemas.observation import (
    DischargeCreate,
    DischargeRead,
    ImportResult,
    QualityReport,
    RainfallCreate,
    RainfallRead,
    WaterLevelCreate,
    WaterLevelRead,
)

# Forecast schemas
from app.schemas.forecast import (
    ForecastRead,
    ForecastRunRequest,
    ForecastCompareRequest,
    ModelInfo,
)

# Alert schemas
from app.schemas.alert import (
    AlertRead,
    AlertRuleCreate,
    AlertRuleRead,
)

__all__ = [
    # Station
    "StationCreate",
    "StationRead",
    "StationUpdate",
    # Observation
    "WaterLevelCreate",
    "WaterLevelRead",
    "DischargeCreate",
    "DischargeRead",
    "RainfallCreate",
    "RainfallRead",
    "ImportResult",
    "QualityReport",
    # Forecast
    "ForecastRead",
    "ForecastRunRequest",
    "ForecastCompareRequest",
    "ModelInfo",
    # Alert
    "AlertRead",
    "AlertRuleCreate",
    "AlertRuleRead",
]
