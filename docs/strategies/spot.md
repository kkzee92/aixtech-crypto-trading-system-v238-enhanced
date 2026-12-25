# Spot Asset Class Strategies (Enhanced v238)

**Focus**: Capital preservation with moderate multi-horizon trend and mean-reversion exposure, regime-aware.

## Primary Approaches
1. **Multi-Horizon Trend Following**
   - EMA crossovers across short (12/26), mid (26/50) and longer (50/100) horizons.
   - Volume confirmation and ATR-based volatility filter.
   - Regime detection: only full size in confirmed trending regimes with horizon alignment.
   - Size scaled by volatility, confidence, and horizon agreement.

2. **Mean Reversion**
   - RSI extremes (<28 / >72) only in ranging regimes (low EMA spread).
   - Smaller size than trend trades; multi-factor confirmation and low volatility preference.

3. **DCA / Accumulation**
   - Time- or volatility-based regular buys for long-term holdings.
   - Hard max allocation per asset; pause on high anomaly.

## Risk Controls
- Max position: 4% of equity per asset (stricter on high vol).
- Daily loss limit triggers kill switch.
- Volume, liquidity, and regime filters.
- Multi-horizon confluence required for larger sizes.
- Anomaly score gating (reject >0.7, reduce >0.5).

## Notes
Simplest entry point. Start here for paper trading. Strategies are educational proxies only.
