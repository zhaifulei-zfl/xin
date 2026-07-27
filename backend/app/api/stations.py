from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.station import Station
from app.schemas.station import StationCreate, StationRead, StationUpdate

router = APIRouter()


@router.get("", response_model=list[StationRead])
async def list_stations(
    type: str | None = Query(None, description="站点类型筛选"),
    is_active: bool | None = Query(None, description="启用状态筛选"),
    search: str | None = Query(None, description="搜索名称或编码"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Station)
    if type:
        stmt = stmt.where(Station.type == type)
    if is_active is not None:
        stmt = stmt.where(Station.is_active == is_active)
    if search:
        stmt = stmt.where(
            Station.name.contains(search) | Station.code.contains(search)
        )
    stmt = stmt.order_by(Station.code).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{station_id}", response_model=StationRead)
async def get_station(station_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Station).where(Station.id == station_id)
    result = await db.execute(stmt)
    station = result.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="站点不存在")
    return station


@router.post("", response_model=StationRead, status_code=201)
async def create_station(data: StationCreate, db: AsyncSession = Depends(get_db)):
    # 检查编码唯一性
    existing = await db.execute(select(Station).where(Station.code == data.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"站点编码 {data.code} 已存在")
    station = Station(**data.model_dump())
    db.add(station)
    await db.flush()
    await db.refresh(station)
    return station


@router.put("/{station_id}", response_model=StationRead)
async def update_station(
    station_id: int, data: StationUpdate, db: AsyncSession = Depends(get_db)
):
    stmt = select(Station).where(Station.id == station_id)
    result = await db.execute(stmt)
    station = result.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="站点不存在")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(station, key, value)
    await db.flush()
    await db.refresh(station)
    return station


@router.delete("/{station_id}", status_code=204)
async def delete_station(station_id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(Station).where(Station.id == station_id)
    result = await db.execute(stmt)
    station = result.scalar_one_or_none()
    if not station:
        raise HTTPException(status_code=404, detail="站点不存在")
    await db.delete(station)
    await db.flush()
