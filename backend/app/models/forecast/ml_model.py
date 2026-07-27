"""
机器学习模型 — XGBoost 时间序列预测

使用滑动窗口构建特征，训练 XGBoost 回归模型进行洪水预报。
"""

from datetime import datetime

import numpy as np

from app.models.forecast.base import ForecastModel


class XGBoostModel(ForecastModel):
    name = "xgboost"
    display_name = "XGBoost 模型"
    description = "基于梯度提升树的机器学习模型，适合中小河流洪水预报"

    def __init__(self):
        self._model = None
        self._window_size = 24      # 滑动窗口大小
        self._last_value = 0.0
        self._trend = 0.0
        self._seasonal_std = 0.0
        self._mean = 0.0
        self._std = 0.0

    def _create_features(self, values: np.ndarray, window: int) -> tuple[np.ndarray, np.ndarray]:
        """创建滑动窗口特征"""
        X, y = [], []
        for i in range(len(values) - window):
            X.append(values[i : i + window])
            y.append(values[i + window])
        return np.array(X), np.array(y)

    def fit(self, timestamps: list[datetime], values: list[float]) -> None:
        """
        使用 XGBoost 训练时间序列预测模型。

        如果 xgboost 不可用，回退到统计方法。
        """
        arr = np.array(values, dtype=float)
        self._mean = float(np.mean(arr))
        self._std = float(np.std(arr)) or 1.0
        self._last_value = float(arr[-1])

        if len(arr) < 24:
            self._trend = 0.0
            return

        try:
            import xgboost as xgb

            window = min(self._window_size, len(arr) // 3)
            self._window_size = window

            X, y = self._create_features(arr, window)
            if len(X) < 5:
                raise ValueError("训练数据不足")

            # 标准化
            self._mean = float(np.mean(y))
            self._std = float(np.std(y)) or 1.0
            X_scaled = (X - self._mean) / self._std
            y_scaled = (y - self._mean) / self._std

            self._model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                verbosity=0,
            )
            self._model.fit(X_scaled, y_scaled)

            # 计算趋势
            diffs = np.diff(arr[-min(48, len(arr)):])
            self._trend = float(np.mean(diffs))

        except ImportError:
            # 回退: 使用简单统计方法
            diffs = np.diff(arr[-min(48, len(arr)):])
            self._trend = float(np.mean(diffs)) if len(diffs) > 0 else 0.0
            self._seasonal_std = float(np.std(arr))

    def predict(
        self,
        timestamps: list[datetime],
        values: list[float],
        lead_time: int,
    ) -> list[float]:
        """
        执行预报。

        有训练好的 XGBoost 模型时: 迭代预测
        回退模式: 趋势 + 随机扰动
        """
        values_arr = np.array(values, dtype=float)

        if self._model is not None and len(values_arr) >= self._window_size:
            return self._predict_xgboost(values_arr, lead_time)
        else:
            return self._predict_statistical(values_arr, lead_time)

    def _predict_xgboost(self, values_arr: np.ndarray, lead_time: int) -> list[float]:
        predictions = []
        current_window = values_arr[-self._window_size :].copy()

        for _ in range(lead_time):
            X = (current_window[-self._window_size :].reshape(1, -1) - self._mean) / self._std
            pred_scaled = self._model.predict(X)[0]
            pred = pred_scaled * self._std + self._mean
            pred = max(0, float(pred))
            predictions.append(pred)
            # 将预测值加入窗口继续迭代
            current_window = np.append(current_window[1:], pred)

        return predictions

    def _predict_statistical(self, values_arr: np.ndarray, lead_time: int) -> list[float]:
        predictions = []
        last_val = values_arr[-1]

        for i in range(lead_time):
            # 趋势 + 衰减
            decay = 0.95 ** i
            noise = np.random.normal(0, abs(self._trend) * 0.5) if self._trend != 0 else 0
            pred = last_val + self._trend * (i + 1) * decay + noise
            predictions.append(max(0, pred))

        return predictions
