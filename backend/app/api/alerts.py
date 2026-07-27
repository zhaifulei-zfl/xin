from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert, AlertRule
from app.schemas.alert import AlertRead, AlertRuleCreate, AlertRuleRead

router = APIRouter()


# ─── Alert Rules ─────────────────────────────────────────────────

@router.get("/rules", response_model=list[AlertRuleRead])
async def list_alert_rules(
    station_id: int | None = Query(None),
    is_active: bool | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AlertRule)
    if station_id is not None:
        stmt = stmt.where(AlertRule.station_id == station_id)
    if is_active is not None:
        stmt = stmt.where(AlertRule.is_active == is_active)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/rules", response_model=AlertRuleRead, status_code=201)
async def create_alert_rule(data: AlertRuleCreate, db: AsyncSession = Depends(get_db)):
    rule = AlertRule(**data.model_dump())
    db.add(rule)
    await db.flush()
    await db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}", status_code=204)
async def delete_alert_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(AlertRule).where(AlertRule.id == rule_id)
    result = await db.execute(stmt)
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="预警规则不存在")
    await db.delete(rule)
    await db.flush()


# ─── Alerts ──────────────────────────────────────────────────────

@router.get("", response_model=list[AlertRead])
async def list_alerts(
    station_id: int | None = Query(None),
    is_resolved: bool | None = Query(None),
    alert_level: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Alert)
    if station_id is not None:
        stmt = stmt.where(Alert.station_id == station_id)
    if is_resolved is not None:
        stmt = stmt.where(Alert.is_resolved == is_resolved)
    if alert_level:
        stmt = stmt.where(Alert.alert_level == alert_level)
    stmt = stmt.order_by(Alert.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.put("/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Alert).where(Alert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="预警不存在")
    from datetime import datetime

    alert.is_resolved = True
    alert.resolved_at = datetime.now()
    await db.flush()
    await db.refresh(alert)
    return alert
