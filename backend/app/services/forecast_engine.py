"""
预报引擎调度模块

协调多种预报模型，提供统一的预报接口。
"""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.forecast_result import ForecastResult, PredictionType
from app.models.forecast.base import ForecastModel
from app.models.forecast.ml_model import XGBoostModel
from app.models.forecast.tank import TankModel
from app.models.forecast.xinanjiang import XinanjiangModel
from app.models.observation import Discharge, WaterLevel

# 注册可用模型
REGISTERED_MODELS: dict[str, type[ForecastModel]] = {
    "xinanjiang": XinanjiangModel,
    "tank": TankModel,
    "xgboost": XGBoostModel,
}


def get_available_models() -> list[ForecastModel]:
    """获取所有已注册的预报模型实例"""
    return [cls() for cls in REGISTERED_MODELS.values()]


def get_model(name: str) -> ForecastModel | None:
    """根据名称获取模型实例"""
    cls = REGISTERED_MODELS.get(name)
    if cls:
        return cls()
    return None


async def run_forecast(
    db: AsyncSession,
    station_id: int,
    model_name: str,
    lead_time: int = 24,
) -> list[ForecastResult]:
    """
    运行预报流程:
    1. 加载历史观测数据
    2. 初始化模型并率定
    3. 执行预报
    4. 结果入库
    """
    model = get_model(model_name)
    if not model:
        raise ValueError(f"未知模型: {model_name}")

    # 加载最近 30 天水位数据
    end_time = datetime.now()
    start_time = end_time - timedelta(days=30)

    wl_stmt = (
        select(WaterLevel)
        .where(
            WaterLevel.station_id == station_id,
            WaterLevel.time >= start_time,
            WaterLevel.time <= end_time,
        )
        .order_by(WaterLevel.time)
    )
    wl_result = await db.execute(wl_stmt)
    wl_records = wl_result.scalars().all()

    if len(wl_records) < 10:
        raise ValueError("观测数据不足（至少需要 10 条记录）")

    timestamps = [r.time for r in wl_records]
    values = [r.value for r in wl_records]

    # 模型率定（拟合）
    model.fit(timestamps, values)

    # 执行预报
    predictions = model.predict(timestamps, values, lead_time)

    # 入库
    results = []
    forecast_time = datetime.now()
    for i, pred_value in enumerate(predictions):
        lead_hour = i + 1
        target_time = end_time + timedelta(hours=lead_hour)

        result = ForecastResult(
            station_id=station_id,
            model_name=model.name,
            forecast_time=forecast_time,
            target_time=target_time,
            lead_time=lead_hour,
            predicted_value=round(pred_value, 3),
            predicted_type=PredictionType.WATER_LEVEL,
            confidence_lower=round(pred_value * 0.95, 3),
            confidence_upper=round(pred_value * 1.05, 3),
        )
        db.add(result)
        results.append(result)

    return results
