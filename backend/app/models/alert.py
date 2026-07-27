import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AlertLevel(str, enum.Enum):
    BLUE = "BLUE"      # 蓝色预警
    YELLOW = "YELLOW"  # 黄色预警
    ORANGE = "ORANGE"  # 橙色预警
    RED = "RED"        # 红色预警


class AlertType(str, enum.Enum):
    WATER_LEVEL = "WATER_LEVEL"
    DISCHARGE = "DISCHARGE"
    RAINFALL = "RAINFALL"


class AlertRule(Base):
    __tablename__ = "alert_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    alert_type: Mapped[AlertType] = mapped_column(Enum(AlertType), nullable=False)
    alert_level: Mapped[AlertLevel] = mapped_column(Enum(AlertLevel), nullable=False)
    threshold_value: Mapped[float] = mapped_column(Float, nullable=False)
    comparison: Mapped[str] = mapped_column(String(2), default=">")  # ">" or "<"
    message_template: Mapped[str] = mapped_column(String(512), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    forecast_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("forecast_results.id", ondelete="SET NULL")
    )
    alert_level: Mapped[AlertLevel] = mapped_column(Enum(AlertLevel), nullable=False)
    alert_type: Mapped[AlertType] = mapped_column(Enum(AlertType), nullable=False)
    threshold_value: Mapped[float] = mapped_column(Float, nullable=False)
    actual_value: Mapped[float] = mapped_column(Float, nullable=False)
    message: Mapped[str] = mapped_column(String(512), default="")
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)

    station = relationship("Station", back_populates="alerts")
    forecast = relationship("ForecastResult", back_populates="alerts")
