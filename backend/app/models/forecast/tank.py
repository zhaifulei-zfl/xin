"""
Tank 模型 — 水箱/串联水箱模型

将流域概化为串联的水箱，每个水箱有边孔（出流）和底孔（下渗）。
出流量的叠加构成流域出口的径流过程。
"""

from datetime import datetime

import numpy as np

from app.models.forecast.base import ForecastModel


class TankModel(ForecastModel):
    name = "tank"
    display_name = "水箱模型"
    description = "串联水箱概念模型，结构简单，参数物理意义明确"

    def __init__(self):
        # 三层水箱参数
        # 边孔出流系数
        self.A1 = 0.1
        self.A2 = 0.15
        # 底孔下渗系数
        self.B0 = 0.2
        self.B1 = 0.1
        # 各层蓄水深阈值
        self.H1 = 15.0
        self.H2 = 10.0
        # 消退系数
        self.DECAY = 0.85

        # 状态
        self._levels = [0.0, 0.0, 0.0]  # 各层蓄水深

    def fit(self, timestamps: list[datetime], values: list[float]) -> None:
        """简化的参数估算"""
        if len(values) < 10:
            return

        arr = np.array(values)
        mean_val = np.mean(arr)
        std_val = np.std(arr)

        # 根据数据的波动范围估算参数
        self.A1 = max(0.05, min(0.3, std_val / mean_val * 0.5)) if mean_val > 0 else 0.1
        self.A2 = self.A1 * 1.5
        self.B0 = self.A1 * 0.8
        self.B1 = self.A1 * 0.5
        self.H1 = mean_val * 0.3
        self.H2 = mean_val * 0.2

        if len(arr) >= 3:
            autocorr = np.corrcoef(arr[:-1], arr[1:])[0, 1]
            self.DECAY = max(0.5, min(0.95, autocorr)) if not np.isnan(autocorr) else 0.85

    def predict(
        self,
        timestamps: list[datetime],
        values: list[float],
        lead_time: int,
    ) -> list[float]:
        """
        基于 Tank 模型概念的外推预报。
        """
        values_arr = np.array(values, dtype=float)

        if len(values_arr) < 3:
            return [values_arr[-1]] * lead_time

        # 当前"输入"基于近期降雨/来水
        recent_vals = values_arr[-6:]
        base_input = np.mean(recent_vals) * self.A1

        predictions = []
        current = values_arr[-1]

        for i in range(lead_time):
            # 模拟水箱出流
            # 上层
            s1 = self._levels[0]
            q1_side = self.A1 * max(0, s1 - self.H1)
            q1_bottom = self.B0 * s1
            self._levels[0] -= (q1_side + q1_bottom)

            # 中层
            s2 = self._levels[1]
            q2_side = self.A2 * max(0, s2 - self.H2)
            q2_bottom = self.B1 * s2
            self._levels[1] -= (q2_side + q2_bottom)

            # 上层下渗成为中层的输入
            self._levels[1] += q1_bottom

            # 总出流
            outflow = q1_side + q2_side

            # 用指数平滑结合出流做预测
            current = self.DECAY * current + (1 - self.DECAY) * (base_input * 0.3 + outflow * 0.7)
            predictions.append(max(0, current))

            # 补充输入（模拟降水输入随时间衰减）
            base_input *= 0.95
            self._levels[0] += base_input

        return predictions
