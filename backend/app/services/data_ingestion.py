import csv
import io
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.observation import Discharge, Rainfall, WaterLevel


OBSERVATION_MODELS = {
    "water_level": WaterLevel,
    "discharge": Discharge,
    "rainfall": Rainfall,
}


async def import_csv_to_observations(
    db: AsyncSession,
    content: bytes,
    data_type: str,
    station_id: int,
) -> dict:
    """
    解析 CSV 内容并导入观测数据。

    预期 CSV 列: time, value[, quality]
    """
    model_class = OBSERVATION_MODELS.get(data_type)
    if not model_class:
        return {"total": 0, "imported": 0, "skipped": 0, "errors": [f"未知数据类型: {data_type}"]}

    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    total = 0
    imported = 0
    skipped = 0
    errors = []

    for row_num, row in enumerate(reader, start=2):
        total += 1
        try:
            time_str = row.get("time", "").strip()
            value_str = row.get("value", "").strip()
            quality = row.get("quality", "GOOD").strip()

            if not time_str or not value_str:
                skipped += 1
                errors.append(f"第 {row_num} 行: 缺少时间或数值")
                continue

            record = model_class(
                station_id=station_id,
                time=datetime.fromisoformat(time_str),
                value=float(value_str),
                quality=quality,
            )
            db.add(record)
            imported += 1
        except (ValueError, KeyError) as e:
            skipped += 1
            errors.append(f"第 {row_num} 行: {str(e)}")

    return {"total": total, "imported": imported, "skipped": skipped, "errors": errors}
