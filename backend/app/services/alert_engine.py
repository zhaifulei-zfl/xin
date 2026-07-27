"""
预警引擎模块

根据预警规则检查当前数据或预报结果，生成预警记录。
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert, AlertRule
from app.models.forecast_result import ForecastResult


async def check_alert_rules(
    db: AsyncSession,
    station_id: int,
    value: float,
    alert_type: str,
    forecast_id: int | None = None,
) -> list[Alert]:
    """
    检查所有该站点和类型的预警规则，如果触发则创建 Alert 记录。

    Args:
        db: 数据库 session
        station_id: 站点 ID
        value: 待检查的值
        alert_type: WATER_LEVEL / DISCHARGE / RAINFALL
        forecast_id: 关联的预报 ID（可选）

    Returns:
        触发的 Alert 列表
    """
    stmt = select(AlertRule).where(
        AlertRule.station_id == station_id,
        AlertRule.alert_type == alert_type,
        AlertRule.is_active == True,
    )
    result = await db.execute(stmt)
    rules = result.scalars().all()

    triggered = []
    for rule in rules:
        is_triggered = False
        if rule.comparison == ">":
            is_triggered = value > rule.threshold_value
        elif rule.comparison == "<":
            is_triggered = value < rule.threshold_value
        elif rule.comparison == ">=":
            is_triggered = value >= rule.threshold_value
        elif rule.comparison == "<=":
            is_triggered = value <= rule.threshold_value

        if is_triggered:
            message = rule.message_template.format(
                station_id=station_id,
                alert_type=alert_type,
                actual_value=round(value, 2),
                threshold_value=rule.threshold_value,
            )
            alert = Alert(
                station_id=station_id,
                forecast_id=forecast_id,
                alert_level=rule.alert_level,
                alert_type=rule.alert_type,
                threshold_value=rule.threshold_value,
                actual_value=value,
                message=message,
            )
            db.add(alert)
            triggered.append(alert)

    return triggered


async def check_forecast_alerts(
    db: AsyncSession,
    forecast: ForecastResult,
) -> list[Alert]:
    """检查预报结果是否触发预警"""
    return await check_alert_rules(
        db,
        station_id=forecast.station_id,
        value=forecast.predicted_value,
        alert_type=forecast.predicted_type.value,
        forecast_id=forecast.id,
    )
