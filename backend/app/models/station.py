import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class StationType(str, enum.Enum):
    HYDROLOGIC = "HYDROLOGIC"      # 水文站
    METEOROLOGIC = "METEOROLOGIC"  # 气象站
    RAINFALL = "RAINFALL"          # 雨量站


class Station(Base):
    __tablename__ = "stations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    type: Mapped[StationType] = mapped_column(Enum(StationType), nullable=False)
    river: Mapped[str | None] = mapped_column(String(128))
    basin: Mapped[str | None] = mapped_column(String(128))
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    elevation: Mapped[float | None] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # 关系
    water_levels = relationship("WaterLevel", back_populates="station", cascade="all, delete-orphan")
    discharges = relationship("Discharge", back_populates="station", cascade="all, delete-orphan")
    rainfalls = relationship("Rainfall", back_populates="station", cascade="all, delete-orphan")
    forecasts = relationship("ForecastResult", back_populates="station", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="station", cascade="all, delete-orphan")
