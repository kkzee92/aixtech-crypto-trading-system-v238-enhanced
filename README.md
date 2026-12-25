# Automated Cryptocurrency Trading Information System (Enhanced v238)

**Educational & Architectural Framework** — Not financial advice. Use at your own risk. No live trading execution. Paper/simulation only.

This enhanced repository (building on v237 and inspired by zeekiankok92 patterns) provides a modular, secure architecture for automated cryptocurrency trading information systems. Focus areas:

- Multi-source data ingestion with validation, multi-horizon analysis, and adaptive indicators
- Asset-class specific adaptive strategies (Spot, Perpetual Futures, Options, DeFi/Yield, Stablecoins) with improved regime detection and confluence
- Mandatory RiskGate with multi-level kill switches, position limits, anomaly-aware gating, and disclosure trails
- Cybersecurity & data security architecture (zero-trust, auditability, advanced anomaly detection, AI-agent harness inspired disclosure trails and safety gates)
- Inspired by AI coding-agent harness patterns (CI gates, PDPA-like guards, disclosure) for safe, auditable decision flows

## Architecture Overview

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Data Layer    │──▶│  Signal Layer  │──▶│   Risk Gate     │
│ (Multi-source, │    │ (Asset-class │    │ (Limits,      │
│ validated,    │    │ specific,   │    │ Sizing, Kill   │
│ multi-horizon)|│    │ regime-aware,│    │ Switch, Anom)  │
│               │    │ anomaly-aware) │    │               │
└──────────────┘    └──────────────┘    └──────────────┘
                                                     │
                                                     ▼
                                            ┌──────────────┐
                                            │  Execution    │
                                            │ (Paper /     │
                                            │  Simulated)  │
                                            └──────────────┘
```

### Core Principles
1. Separation of concerns: Signals never execute.
2. RiskGate is mandatory and deterministic.
3. Least privilege for any API keys (trade-only, no withdrawal).
4. Full auditability with HMAC-signed logs and disclosure trails.
5. Multiple independent kill switches.
6. Zero-trust for feeds, secrets, and strategy outputs.
7. Anomaly detection on data, signals, and system behavior.
8. Agent-harness style safety gates and transparency.

## Asset Class Strategies (Enhanced v238)

Detailed adaptive outlines in `docs/strategies/`:
- **Spot**: Multi-horizon trend following + mean reversion + DCA with volume/volatility/regime filters and improved confluence.
- **Perpetual Futures**: Funding-rate aware momentum, basis trading, strict leverage caps, volatility regime adaptation.
- **Options**: Volatility regime detection, directional with Greeks awareness (educational).
- **DeFi / Yield**: LP monitoring, impermanent loss alerts, audited-protocol filters, liquidity checks.
- **Stablecoins**: Depeg detection, yield arb with capital preservation priority.

## Security & Data Architecture

Expanded in `docs/security-architecture.md`:
- Comprehensive threat model
- Zero-trust secrets & network
- Data validation & multi-source consensus
- Advanced anomaly detection module
- Monitoring, incident response, and compliance notes
- AI-agent harness inspired elements (disclosure trail, safety guards)

## Getting Started

```bash
git clone https://github.com/kkzee92/aixtech-crypto-trading-system-v238-enhanced.git
cd aixtech-crypto-trading-system-v238-enhanced
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
PYTHONPATH=src python -m main
```

**Disclaimer**: Educational project only. Crypto trading involves substantial risk of loss. This system contains no live order execution. Always DYOR and consult professionals.

## License
MIT
