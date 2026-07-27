from fastapi import APIRouter

from app.api.stations import router as stations_router
from app.api.observations import router as observations_router
from app.api.forecasts import router as forecasts_router
from app.api.alerts import router as alerts_router

api_router = APIRouter()

api_router.include_router(stations_router, prefix="/stations", tags=["站点管理"])
api_router.include_router(observations_router, prefix="/observations", tags=["观测数据"])
api_router.include_router(forecasts_router, prefix="/forecasts", tags=["洪水预报"])
api_router.include_router(alerts_router, prefix="/alerts", tags=["预警管理"])
