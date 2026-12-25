"""Advanced anomaly detection module (educational v238).

Flags unusual price moves, volume spikes, multi-horizon inconsistency, or feed issues.
High scores force RiskGate rejection or size reduction. Enhanced with additional factors.
"""
from typing import Dict, Any
import numpy as np

class AnomalyDetector:
    def __init__(self, price_z_threshold: float = 3.0, volume_mult: float = 4.5):
        self.price_z_threshold = price_z_threshold
        self.volume_mult = volume_mult

    def score_data(self, market_data: Dict[str, Any]) -> float:
        """Return anomaly score 0.0 (normal) to 1.0 (extreme)."""
        ohlcv = market_data.get("ohlcv", [])
        if len(ohlcv) < 50:
            return 0.65  # insufficient data is anomalous

        closes = np.array([c[4] for c in ohlcv])
        volumes = np.array([c[5] for c in ohlcv])

        # Price z-score of latest return
        returns = np.diff(closes) / closes[:-1]
        if len(returns) > 20:
            recent_mean = np.mean(returns[-30:])
            recent_std = np.std(returns[-30:]) + 1e-8
            z = abs((returns[-1] - recent_mean) / recent_std)
            price_score = min(1.0, z / self.price_z_threshold)
        else:
            price_score = 0.0

        # Volume spike
        avg_vol = np.mean(volumes[-40:]) if len(volumes) > 40 else np.mean(volumes)
        vol_score = min(1.0, volumes[-1] / (avg_vol * self.volume_mult + 1e-8))

        # Multi-horizon inconsistency
        short_ret = (closes[-1] - closes[-5]) / closes[-5] if len(closes) > 5 else 0
        mid_ret = (closes[-1] - closes[-20]) / closes[-20] if len(closes) > 20 else 0
        long_ret = (closes[-1] - closes[-50]) / closes[-50] if len(closes) > 50 else 0
        inconsistency = abs(short_ret - mid_ret) + abs(mid_ret - long_ret)
        inc_score = min(1.0, inconsistency * 1.5)

        # Extreme ATR proxy as volatility anomaly
        atr_proxy = np.mean([max(c[2]-c[3], abs(c[2]-closes[i-1]), abs(c[3]-closes[i-1])) for i, c in enumerate(ohlcv[-15:], 1)]) / closes[-1] if len(ohlcv) > 15 else 0
        vol_anom = min(1.0, atr_proxy / 0.08)  # high if >8% ATR

        return max(price_score, vol_score * 0.65, inc_score * 0.55, vol_anom * 0.4)
