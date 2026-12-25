"""Orchestration entry point for the enhanced v238 educational automated trading information system.

Demonstrates multi-asset data → multi-horizon signal → anomaly check → risk-gate (with disclosure trail) flow in paper / simulation mode.
No live order placement. Builds on prior and zeekiankok92 agent patterns.
"""
import logging
from typing import Dict, Any

from data_layer import MarketDataClient
from signal_layer import SignalGenerator
from risk_gate import RiskGate, ProposedTrade, PortfolioState
from anomaly import AnomalyDetector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_demo(symbols: list = None, equity: float = 10000.0, asset_classes: list = None):
    if symbols is None:
        symbols = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
    if asset_classes is None:
        asset_classes = ["spot", "spot", "spot"]
    logger.info("Starting enhanced v238 educational demo (paper / read-only)")

    client = MarketDataClient(sandbox=True)
    sig_gen = SignalGenerator()
    gate = RiskGate()
    anomaly = AnomalyDetector()
    portfolio = PortfolioState(equity=equity, daily_pnl=0.0)

    for symbol, ac in zip(symbols, asset_classes):
        logger.info(f"Processing {symbol} as {ac}")
        try:
            ohlcv = client.fetch_ohlcv(symbol, timeframe="1h", limit=200)
            ticker = client.fetch_ticker(symbol)
        except Exception as e:
            logger.warning(f"Market data fetch failed for {symbol}: {e}")
            base = 60000 if "BTC" in symbol else (3000 if "ETH" in symbol else 150)
            ohlcv = [[i, base + i*5, base+50, base-40, base + i*3, 80 + i] for i in range(200)]
            ticker = {"last": ohlcv[-1][4]}

        market_data = {"ohlcv": ohlcv, "symbol": symbol, "ticker": ticker}

        # Anomaly check on data
        anom_score = anomaly.score_data(market_data)
        logger.info(f"Anomaly score for {symbol}: {anom_score:.2f}")

        # Signal (multi-horizon, regime-aware)
        signal = sig_gen.generate(market_data, asset_class=ac)
        logger.info(f"Signal: {signal}")

        # Risk gate (anomaly-aware, with audit signature)
        if signal["action"] in ("buy", "sell") and signal["confidence"] > 0.4 and anom_score < 0.6:
            trade = ProposedTrade(
                symbol=symbol,
                side=signal["action"],
                size=equity * signal["size_suggestion"] / (ticker.get("last") or 1),
                price=ticker.get("last"),
                asset_class=ac,
                confidence=signal["confidence"],
                reason=signal["reason"],
            )
            approved, reason = gate.evaluate(trade, portfolio, anomaly_score=anom_score)
            logger.info(f"RiskGate: approved={approved}, reason={reason}")
            if approved:
                logger.info("Paper trade would be recorded here with disclosure trail (no live execution)")
        else:
            logger.info("No actionable signal, low confidence, or high anomaly")

    logger.info("Demo complete. See docs/ for strategy and security details.")

if __name__ == "__main__":
    run_demo()
