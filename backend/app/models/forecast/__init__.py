from app.models.forecast.base import ForecastModel
from app.models.forecast.xinanjiang import XinanjiangModel
from app.models.forecast.tank import TankModel
from app.models.forecast.ml_model import XGBoostModel

__all__ = [
    "ForecastModel",
    "XinanjiangModel",
    "TankModel",
    "XGBoostModel",
]
