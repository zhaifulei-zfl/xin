from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.forecast_result import ForecastResult
from app.schemas.forecast import (
    ForecastCompareRequest,
    ForecastRead,
    ForecastRunRequest,
    ModelInfo,
)
from app.services.forecast_engine import get_available_models, run_forecast

router = APIRouter()


@router.get("/models", response_model=list[ModelInfo])
async def list_models():
    """获取可用的预报模型列表"""
    return [
        ModelInfo(
            name=m.name,
            display_name=m.display_name,
            description=m.description,
        )
        for m in get_available_models()
    ]


@router.post("/run", response_model=list[ForecastRead])
async def execute_forecast(
    request: ForecastRunRequest,
    db: AsyncSession = Depends(get_db),
):
    """运行洪水预报"""
    try:
        results = await run_forecast(db, request.station_id, request.model_name, request.lead_time)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not results:
        raise HTTPException(400, "无法执行预报，请检查站点数据和模型参数")
    return results


@router.get("", response_model=list[ForecastRead])
async def list_forecasts(
    station_id: int = Query(..., description="站点 ID"),
    model_name: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(ForecastResult).where(ForecastResult.station_id == station_id)
    if model_name:
        stmt = stmt.where(ForecastResult.model_name == model_name)
    stmt = stmt.order_by(ForecastResult.forecast_time.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{forecast_id}", response_model=ForecastRead)
async def get_forecast(forecast_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(ForecastResult).where(ForecastResult.id == forecast_id)
    result = await db.execute(stmt)
    forecast = result.scalar_one_or_none()
    if not forecast:
        raise HTTPException(status_code=404, detail="预报记录不存在")
    return forecast


@router.get("/data/compare", response_model=dict)
async def compare_forecast_vs_observed(
    station_id: int = Query(...),
    start_time: str = Query(...),
    end_time: str = Query(...),
    predicted_type: str = Query("WATER_LEVEL"),
    db: AsyncSession = Depends(get_db),
):
    """获取预报 vs 实测对比数据（供前端图表使用）"""
    from datetime import datetime

    from app.models.observation import Discharge, WaterLevel

    start_dt = datetime.fromisoformat(start_time)
    end_dt = datetime.fromisoformat(end_time)

    # 获取预报数据
    forecast_stmt = select(ForecastResult).where(
        ForecastResult.station_id == station_id,
        ForecastResult.predicted_type == predicted_type,
        ForecastResult.target_time >= start_dt,
        ForecastResult.target_time <= end_dt,
    ).order_by(ForecastResult.target_time)
    forecast_result = await db.execute(forecast_stmt)
    forecasts = forecast_result.scalars().all()

    # 获取实测数据
    obs_model = WaterLevel if predicted_type == "WATER_LEVEL" else Discharge
    obs_stmt = select(obs_model).where(
        obs_model.station_id == station_id,
        obs_model.time >= start_dt,
        obs_model.time <= end_dt,
    ).order_by(obs_model.time)
    obs_result = await db.execute(obs_stmt)
    observations = obs_result.scalars().all()

    return {
        "forecasts": [
            {
                "time": f.target_time.isoformat(),
                "value": f.predicted_value,
                "lower": f.confidence_lower,
                "upper": f.confidence_upper,
                "model": f.model_name,
            }
            for f in forecasts
        ],
        "observations": [
            {"time": o.time.isoformat(), "value": o.value}
            for o in observations
        ],
    }
