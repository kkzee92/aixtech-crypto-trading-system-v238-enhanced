"""Signal Layer: Asset-class aware multi-factor adaptive signal generation (educational v238).

Supports multi-horizon trend, mean-reversion, regime detection with improved indicators.
All signals are suggestions only — must pass RiskGate. Includes disclosure-friendly reasons.
"""
from typing import Dict, Any, List
import numpy as np

class SignalGenerator:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.rsi_period = self.config.get("rsi_period", 14)
        self.ema_fast = self.config.get("ema_fast", 12)
        self.ema_slow = self.config.get("ema_slow", 26)
        self.ema_long = self.config.get("ema_long", 50)
        self.ema_very_long = self.config.get("ema_very_long", 100)

    def _rsi(self, closes: List[float], period: int = 14) -> float:
        if len(closes) < period + 1:
            return 50.0
        deltas = np.diff(closes[-period-1:])
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        avg_gain = np.mean(gains) if np.any(gains) else 0
        avg_loss = np.mean(losses) if np.any(losses) else 1e-8
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def _ema(self, closes: List[float], period: int) -> float:
        if len(closes) < period:
            return closes[-1] if closes else 0.0
        k = 2 / (period + 1)
        ema = closes[0]
        for price in closes[1:]:
            ema = price * k + ema * (1 - k)
        return ema

    def _atr_proxy(self, ohlcv: List, period: int = 14) -> float:
        if len(ohlcv) < period + 1:
            return 0.0
        trs = []
        for i in range(1, min(period+1, len(ohlcv))):
            high, low, prev_close = ohlcv[-i][2], ohlcv[-i][3], ohlcv[-i-1][4]
            tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
            trs.append(tr)
        return np.mean(trs) if trs else 0.0

    def generate(self, market_data: Dict[str, Any], asset_class: str = "spot") -> Dict[str, Any]:
        ohlcv = market_data.get("ohlcv", [])
        if len(ohlcv) < 60:
            return {
                "action": "hold",
                "confidence": 0.0,
                "size_suggestion": 0.0,
                "reason": "Insufficient data",
                "asset_class": asset_class,
                "regime": "unknown"
            }

        closes = [c[4] for c in ohlcv]
        volumes = [c[5] for c in ohlcv]
        rsi = self._rsi(closes, self.rsi_period)
        ema_fast = self._ema(closes, self.ema_fast)
        ema_slow = self._ema(closes, self.ema_slow)
        ema_long = self._ema(closes, min(self.ema_long, len(closes)))
        ema_vlong = self._ema(closes, min(self.ema_very_long, len(closes)))
        last_close = closes[-1]
        avg_vol = np.mean(volumes[-25:]) if len(volumes) >= 25 else np.mean(volumes)
        atr = self._atr_proxy(ohlcv)
        atr_pct = atr / last_close if last_close else 0

        # Enhanced regime detection
        short_up = ema_fast > ema_slow and last_close > ema_fast
        mid_up = ema_slow > ema_long and last_close > ema_slow
        long_up = ema_long > ema_vlong and last_close > ema_long
        trending_up = short_up and mid_up
        ranging = abs(ema_fast - ema_slow) / last_close < 0.008
        regime = "trending" if trending_up else ("ranging" if ranging else "mixed")

        trend_up = short_up
        trend_down = ema_fast < ema_slow and last_close < ema_fast
        oversold = rsi < 28
        overbought = rsi > 72
        volume_confirm = volumes[-1] > avg_vol * 1.15
        low_vol = atr_pct < 0.025
        high_vol = atr_pct > 0.06

        # Asset-class specific size adjustments
        size_mult = 1.0
        conf_boost = 1.0
        if asset_class == "futures":
            size_mult = 0.35
            conf_boost = 0.9  # stricter
        elif asset_class == "defi":
            size_mult = 0.2
        elif asset_class == "options":
            size_mult = 0.15
        elif asset_class == "stable":
            size_mult = 0.5

        # Multi-horizon confluence
        confluence = 1.0 if long_up and mid_up and trend_up else (0.75 if mid_up else 0.6)

        if trend_up and volume_confirm and not overbought and regime == "trending" and low_vol and not high_vol:
            conf = 0.78 * confluence * conf_boost
            return {
                "action": "buy",
                "confidence": min(0.9, conf),
                "size_suggestion": 0.01 * size_mult,
                "reason": f"Multi-horizon trend up (regime={regime}, horizons aligned), RSI={rsi:.1f}, ATR%={atr_pct:.3f}, vol confirm",
                "asset_class": asset_class,
                "regime": regime
            }
        elif trend_down and volume_confirm and not oversold:
            conf = 0.72 * confluence * conf_boost
            return {
                "action": "sell",
                "confidence": min(0.85, conf),
                "size_suggestion": 0.008 * size_mult,
                "reason": f"Trend down, RSI={rsi:.1f}, regime={regime}",
                "asset_class": asset_class,
                "regime": regime
            }
        elif oversold and ranging and not trend_down and low_vol:
            return {
                "action": "buy",
                "confidence": 0.48 * conf_boost,
                "size_suggestion": 0.005 * size_mult,
                "reason": f"Mean reversion in ranging regime: RSI oversold ({rsi:.1f})",
                "asset_class": asset_class,
                "regime": regime
            }
        elif overbought and ranging and not trend_up:
            return {
                "action": "sell",
                "confidence": 0.48 * conf_boost,
                "size_suggestion": 0.005 * size_mult,
                "reason": f"Mean reversion: RSI overbought ({rsi:.1f}) in ranging",
                "asset_class": asset_class,
                "regime": regime
            }

        return {
            "action": "hold",
            "confidence": 0.2,
            "size_suggestion": 0.0,
            "reason": f"No clear multi-horizon signal (RSI={rsi:.1f}, regime={regime}, EMAs aligned={trending_up})",
            "asset_class": asset_class,
            "regime": regime
        }
