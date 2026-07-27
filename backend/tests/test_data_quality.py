"""数据质量控制模块测试"""

import pytest
from datetime import datetime, timedelta

from app.services.data_quality import (
    check_range,
    check_rate_of_change,
    detect_missing,
)


class TestRangeCheck:
    def test_water_level_normal(self):
        assert check_range(5.0, "water_level") == "GOOD"

    def test_water_level_extreme(self):
        assert check_range(150.0, "water_level") == "SUSPICIOUS"

    def test_rainfall_negative(self):
        assert check_range(-5.0, "rainfall") == "SUSPICIOUS"

    def test_discharge_ok(self):
        assert check_range(1000.0, "discharge") == "GOOD"


class TestRateCheck:
    def test_normal_change(self):
        now = datetime(2025, 6, 1, 0)
        times = [now + timedelta(hours=i) for i in range(5)]
        values = [10.0, 10.5, 11.0, 11.5, 12.0]
        flags = check_rate_of_change(values, times, "water_level")
        assert all(f == "GOOD" for f in flags)

    def test_rapid_change(self):
        now = datetime(2025, 6, 1, 0)
        times = [now, now + timedelta(hours=1)]
        values = [10.0, 20.0]  # 10m in 1 hour
        flags = check_rate_of_change(values, times, "water_level")
        assert flags[1] == "SUSPICIOUS"


class TestMissingDetection:
    def test_no_missing(self):
        now = datetime(2025, 6, 1, 0)
        times = [now + timedelta(hours=i) for i in range(5)]
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        missing = detect_missing(values, times, expected_interval_hours=1.0)
        assert len(missing) == 0

    def test_one_gap(self):
        now = datetime(2025, 6, 1, 0)
        times = [
            now,
            now + timedelta(hours=1),
            now + timedelta(hours=4),  # gap of 3 hours
        ]
        values = [1.0, 2.0, 5.0]
        missing = detect_missing(values, times, expected_interval_hours=1.0)
        assert len(missing) == 1
        assert missing[0]["expected_count"] == 2
