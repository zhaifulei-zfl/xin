from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.observation import (
    DataQuality,
    Discharge,
    Rainfall,
    WaterLevel,
)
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
from app.services.data_ingestion import import_csv_to_observations

router = APIRouter()


# ─── Water Level ────────────────────────────────────────────────

@router.get("/water-level", response_model=list[WaterLevelRead])
async def list_water_levels(
    station_id: int = Query(..., description="站点 ID"),
    start_time: datetime = Query(..., description="开始时间"),
    end_time: datetime = Query(..., description="结束时间"),
    quality: str | None = Query(None, description="数据质量筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(5000, ge=1, le=50000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(WaterLevel).where(
        WaterLevel.station_id == station_id,
        WaterLevel.time >= start_time,
        WaterLevel.time <= end_time,
    )
    if quality:
        stmt = stmt.where(WaterLevel.quality == quality)
    stmt = stmt.order_by(WaterLevel.time).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/water-level", response_model=WaterLevelRead, status_code=201)
async def create_water_level(data: WaterLevelCreate, db: AsyncSession = Depends(get_db)):
    record = WaterLevel(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


# ─── Discharge ───────────────────────────────────────────────────

@router.get("/discharge", response_model=list[DischargeRead])
async def list_discharges(
    station_id: int = Query(..., description="站点 ID"),
    start_time: datetime = Query(..., description="开始时间"),
    end_time: datetime = Query(..., description="结束时间"),
    quality: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(5000, ge=1, le=50000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Discharge).where(
        Discharge.station_id == station_id,
        Discharge.time >= start_time,
        Discharge.time <= end_time,
    )
    if quality:
        stmt = stmt.where(Discharge.quality == quality)
    stmt = stmt.order_by(Discharge.time).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/discharge", response_model=DischargeRead, status_code=201)
async def create_discharge(data: DischargeCreate, db: AsyncSession = Depends(get_db)):
    record = Discharge(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


# ─── Rainfall ────────────────────────────────────────────────────

@router.get("/rainfall", response_model=list[RainfallRead])
async def list_rainfalls(
    station_id: int = Query(..., description="站点 ID"),
    start_time: datetime = Query(..., description="开始时间"),
    end_time: datetime = Query(..., description="结束时间"),
    quality: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(5000, ge=1, le=50000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Rainfall).where(
        Rainfall.station_id == station_id,
        Rainfall.time >= start_time,
        Rainfall.time <= end_time,
    )
    if quality:
        stmt = stmt.where(Rainfall.quality == quality)
    stmt = stmt.order_by(Rainfall.time).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/rainfall", response_model=RainfallRead, status_code=201)
async def create_rainfall(data: RainfallCreate, db: AsyncSession = Depends(get_db)):
    record = Rainfall(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


# ─── Import ──────────────────────────────────────────────────────

@router.post("/import", response_model=ImportResult)
async def import_data(
    file: UploadFile,
    data_type: str = Query(..., description="water_level / discharge / rainfall"),
    station_id: int = Query(..., description="目标站点 ID"),
    db: AsyncSession = Depends(get_db),
):
    """批量导入 CSV 数据"""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(400, "仅支持 CSV 文件")
    content = await file.read()
    result = await import_csv_to_observations(
        db, content, data_type, station_id
    )
    return result


# ─── Quality Report ──────────────────────────────────────────────

@router.get("/quality-report", response_model=QualityReport)
async def get_quality_report(
    station_id: int = Query(..., description="站点 ID"),
    db: AsyncSession = Depends(get_db),
):
    """获取某站点的数据质量统计"""
    async def count_quality(model):
        result = await db.execute(
            select(model.quality, func.count()).where(
                model.station_id == station_id
            ).group_by(model.quality)
        )
        return dict(result.all())

    wl_counts = await count_quality(WaterLevel)
    d_counts = await count_quality(Discharge)
    r_counts = await count_quality(Rainfall)

    # 合并所有类型
    merged = {}
    for counts in [wl_counts, d_counts, r_counts]:
        for k, v in counts.items():
            merged[k.value if hasattr(k, "value") else k] = (
                merged.get(k.value if hasattr(k, "value") else k, 0) + v
            )

    total = sum(merged.values())
    return QualityReport(
        total=total,
        good=merged.get("GOOD", 0),
        suspicious=merged.get("SUSPICIOUS", 0),
        bad=merged.get("BAD", 0),
        missing=merged.get("MISSING", 0),
        interpolated=merged.get("INTERPOLATED", 0),
    )
