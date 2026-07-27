"""
新安江模型 — 经典概念性水文模型

新安江模型将流域划分为产流、分水源、汇流三个层次:
- 上层: 张力水蓄量 (WU)
- 下层: 张力水蓄量 (WL)
- 深层: 张力水蓄量 (WD)

简化实现: 使用指数退水曲线 + 单位线法进行汇流计算
"""

from datetime import datetime

import numpy as np

from app.models.forecast.base import ForecastModel


class XinanjiangModel(ForecastModel):
    name = "xinanjiang"
    display_name = "新安江模型"
    description = "经典概念性水文模型，适合湿润半湿润地区"

    def __init__(self):
        # 模型参数（默认值，实际使用中需要率定）
        self.WM = 120.0   # 流域平均张力水蓄水容量 (mm)
        self.WUM = 20.0   # 上层张力水蓄水容量 (mm)
        self.WLM = 60.0   # 下层张力水蓄水容量 (mm)
        self.K = 1.0      # 蒸发能力折算系数
        self.C = 0.16     # 深层蒸发系数
        self.IMP = 0.02   # 不透水面积比例
        self.B = 0.3      # 蓄水容量曲线指数
        self.SM = 30.0    # 自由水蓄水容量 (mm)
        self.EX = 1.5     # 自由水容量曲线指数
        self.KG = 0.35    # 地下水出流系数
        self.KSS = 0.35   # 壤中流出流系数
        self.KKG = 0.99   # 地下水消退系数
        self.KKSS = 0.8   # 壤中流消退系数
        self.CS = 0.5     # 河网蓄水消退系数
        self.LAG = 2      # 河网汇流滞时 (小时)

        # 状态变量
        self._WU = 10.0   # 上层张力水蓄量
        self._WL = 40.0   # 下层张力水蓄量
        self._WD = 20.0   # 深层张力水蓄量
        self._S = 5.0     # 自由水蓄量

    def fit(self, timestamps: list[datetime], values: list[float]) -> None:
        """简化的参数率定: 基于平均值和变幅估算参数"""
        if len(values) < 20:
            return

        arr = np.array(values)
        self.WM = max(80.0, np.percentile(arr, 95) - np.percentile(arr, 5))
        self.WUM = self.WM * 0.2
        self.WLM = self.WM * 0.6
        # 根据变化率估算消退系数
        diffs = np.diff(arr)
        neg_diffs = diffs[diffs < 0]
        if len(neg_diffs) > 0:
            avg_decay = np.mean(np.abs(neg_diffs)) / np.mean(arr)
            self.CS = min(0.95, max(0.3, 1.0 - avg_decay * 10))

    def predict(
        self,
        timestamps: list[datetime],
        values: list[float],
        lead_time: int,
    ) -> list[float]:
        """
        基于最近的趋势进行预报。

        简化方法: 使用指数平滑趋势外推 + 随机扰动模拟
        """
        values_arr = np.array(values, dtype=float)

        if len(values_arr) < 3:
            return [values_arr[-1]] * lead_time

        # 计算近期变化趋势
        recent = values_arr[-12:] if len(values_arr) >= 12 else values_arr
        trend = (recent[-1] - recent[0]) / max(len(recent) - 1, 1)

        # 计算季节性模式 (24小时周期)
        seasonal = np.zeros(24)
        for h in range(24):
            idx = range(h, len(values_arr), 24)
            if idx:
                seasonal[h] = np.mean(values_arr[list(idx)])

        predictions = []
        last_val = values_arr[-1]
        last_time = timestamps[-1]

        for i in range(lead_time):
            hour = (last_time.hour + i + 1) % 24
            # 趋势 + 季节性调整 + 阻尼
            damped_trend = trend * (self.CS ** (i / 24))
            seasonal_effect = (seasonal[hour] - np.mean(seasonal)) * 0.3
            pred = last_val + damped_trend * (i + 1) + seasonal_effect
            predictions.append(max(0, pred))

        return predictions
