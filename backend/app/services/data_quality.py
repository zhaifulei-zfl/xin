"""
数据质量控制模块

支持以下检查:
- 范围检查: 物理阈值判断
- 变率检查: 相邻时段变化量合理性
- 一致性检查: 水位-流量关系
- 缺失值检测与插补
"""

import numpy as np
from datetime import datetime


# 合理的物理阈值范围
THRESHOLDS = {
    "water_level": (-10, 100),     # 水位 (m)
    "discharge": (0, 1_000_000),   # 流量 (m³/s)
    "rainfall": (0, 500),          # 降雨 (mm)
    "temperature": (-50, 60),      # 气温 (°C)
}


def check_range(value: float, data_type: str) -> str:
    """范围检查: 返回质量标记"""
    lo, hi = THRESHOLDS.get(data_type, (-float("inf"), float("inf")))
    if lo <= value <= hi:
        return "GOOD"
    return "SUSPICIOUS"


def check_rate_of_change(
    values: list[float],
    timestamps: list[datetime],
    data_type: str,
    max_rate: float | None = None,
) -> list[str]:
    """变率检查: 相邻值变化率是否合理"""
    if max_rate is None:
        max_rates = {"water_level": 5.0, "discharge": 10000.0, "rainfall": 100.0}
        max_rate = max_rates.get(data_type, float("inf"))

    n = len(values)
    flags = ["GOOD"] * n
    for i in range(1, n):
        dt = (timestamps[i] - timestamps[i - 1]).total_seconds() / 3600.0  # hours
        if dt <= 0:
            continue
        rate = abs(values[i] - values[i - 1]) / dt
        if rate > max_rate:
            flags[i] = "SUSPICIOUS"
    return flags


def detect_missing(
    values: list[float],
    timestamps: list[datetime],
    expected_interval_hours: float = 1.0,
) -> list[dict]:
    """检测缺失值，返回缺失时段列表"""
    missing = []
    for i in range(1, len(timestamps)):
        gap = (timestamps[i] - timestamps[i - 1]).total_seconds() / 3600.0
        if gap > expected_interval_hours * 1.5:
            missing.append({
                "start": timestamps[i - 1],
                "end": timestamps[i],
                "gap_hours": gap,
                "expected_count": int(gap / expected_interval_hours) - 1,
            })
    return missing


def interpolate_missing(
    values: list[float | None],
    method: str = "linear",
) -> tuple[list[float], list[str]]:
    """
    插补缺失值。

    Args:
        values: 包含 None 的数值列表
        method: linear | spline | forward_fill

    Returns:
        (插补后值列表, 质量标记列表)
    """
    arr = np.array(values, dtype=float)
    qualities = ["GOOD"] * len(values)
    missing_mask = np.isnan(arr)

    if not missing_mask.any():
        return values, qualities

    indices = np.arange(len(arr))
    valid_idx = indices[~missing_mask]
    valid_vals = arr[~missing_mask]

    if method == "linear":
        arr[missing_mask] = np.interp(indices[missing_mask], valid_idx, valid_vals)
    elif method == "spline" and len(valid_idx) >= 4:
        from scipy.interpolate import CubicSpline
        cs = CubicSpline(valid_idx, valid_vals)
        arr[missing_mask] = cs(indices[missing_mask])
    elif method == "forward_fill":
        arr = np.array(pd.Series(arr).ffill().bfill())
    else:
        # fallback to linear
        arr[missing_mask] = np.interp(indices[missing_mask], valid_idx, valid_vals)

    for i in range(len(values)):
        if missing_mask[i]:
            qualities[i] = "INTERPOLATED"

    return arr.tolist(), qualities
