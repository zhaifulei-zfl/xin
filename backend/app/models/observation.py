import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DataQuality(str, enum.Enum):
    GOOD = "GOOD"
    SUSPICIOUS = "SUSPICIOUS"
    BAD = "BAD"
    MISSING = "MISSING"
    INTERPOLATED = "INTERPOLATED"


class RainfallInterval(str, enum.Enum):
    H1 = "1H"
    H3 = "3H"
    H6 = "6H"
    H12 = "12H"
    H24 = "24H"


class WaterLevel(Base):
    __tablename__ = "water_levels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    quality: Mapped[DataQuality] = mapped_column(Enum(DataQuality), default=DataQuality.GOOD)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    station = relationship("Station", back_populates="water_levels")


class Discharge(Base):
    __tablename__ = "discharges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    quality: Mapped[DataQuality] = mapped_column(Enum(DataQuality), default=DataQuality.GOOD)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    station = relationship("Station", back_populates="discharges")


class Rainfall(Base):
    __tablename__ = "rainfalls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    interval: Mapped[RainfallInterval] = mapped_column(
        Enum(RainfallInterval), default=RainfallInterval.H1
    )
    quality: Mapped[DataQuality] = mapped_column(Enum(DataQuality), default=DataQuality.GOOD)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    station = relationship("Station", back_populates="rainfalls")
