"""
预报模型抽象基类
"""

from abc import ABC, abstractmethod
from datetime import datetime


class ForecastModel(ABC):
    """所有预报模型必须实现的接口"""

    name: str = "base"
    display_name: str = "基础模型"
    description: str = ""

    @abstractmethod
    def fit(self, timestamps: list[datetime], values: list[float]) -> None:
        """使用历史数据率定/训练模型"""
        ...

    @abstractmethod
    def predict(
        self,
        timestamps: list[datetime],
        values: list[float],
        lead_time: int,
    ) -> list[float]:
        """
        执行预报。

        Args:
            timestamps: 历史时间序列
            values: 历史数值序列
            lead_time: 预见期 (小时)

        Returns:
            预报值列表，长度 = lead_time
        """
        ...

    @staticmethod
    def evaluate(
        observed: list[float],
        predicted: list[float],
    ) -> dict:
        """
        精度评定指标:
        - NSE: Nash-Sutcliffe 效率系数 (越接近1越好)
        - RMSE: 均方根误差
        - MAE: 平均绝对误差
        """
        import numpy as np

        obs = np.array(observed)
        pred = np.array(predicted)

        # 只计算有对应观测值的位置
        valid = ~np.isnan(obs) & ~np.isnan(pred)
        if valid.sum() < 2:
            return {"NSE": None, "RMSE": None, "MAE": None}

        obs = obs[valid]
        pred = pred[valid]

        # NSE
        nse = 1 - np.sum((obs - pred) ** 2) / np.sum((obs - obs.mean()) ** 2)

        # RMSE
        rmse = np.sqrt(np.mean((obs - pred) ** 2))

        # MAE
        mae = np.mean(np.abs(obs - pred))

        return {
            "NSE": round(float(nse), 4),
            "RMSE": round(float(rmse), 4),
            "MAE": round(float(mae), 4),
        }
