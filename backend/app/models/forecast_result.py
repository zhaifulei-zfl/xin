import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PredictionType(str, enum.Enum):
    WATER_LEVEL = "WATER_LEVEL"
    DISCHARGE = "DISCHARGE"


class ForecastResult(Base):
    __tablename__ = "forecast_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    model_name: Mapped[str] = mapped_column(String(64), nullable=False)
    forecast_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    target_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    lead_time: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_value: Mapped[float] = mapped_column(Float, nullable=False)
    predicted_type: Mapped[PredictionType] = mapped_column(Enum(PredictionType), nullable=False)
    confidence_lower: Mapped[float | None] = mapped_column(Float)
    confidence_upper: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    station = relationship("Station", back_populates="forecasts")
    alerts = relationship("Alert", back_populates="forecast")
