# stockmarket2

**Fundamental Valuation & Financial Modeling** — a Python engine that calculates the intrinsic mathematical value of a company, separate from stock-price hype, using a Discounted Cash Flow (DCF) model and a structural peer-comparison matrix.

This is Project 2 in the DecodeLabs Market Technician program (Project 1: [Technical Analysis & Price Action](#) — the systematic TA/backtesting repo). Where Project 1 is about *when* to trade, this project is about *what something is actually worth* — extracting raw figures directly from SEC filings (10-K/10-Q), projecting future cash flow, and applying a mechanical Margin-of-Safety rule before ever looking at the current stock price.

> **Status:** personal project / private use. Not financial advice. See [Disclaimer](#disclaimer).

---

## Worked example: Apple Inc. (AAPL), Q2 FY2026

The engine ships with a fully worked example using Apple's Q2 FY2026 10-Q (three months ended March 28, 2026), reproducing the project's published verdict:

| Metric | Value |
|---|---|
| Current Market Price | $308.82 |
| Conservative Intrinsic Value (DCF) | **$232.02** |
| Optimistic Bull Case Intrinsic Value | $347.25 |
| Margin of Safety Max Purchase Price (30% discount) | **$162.41** |
| P/E vs. structural peers (MSFT, GOOGL) | +37.9% premium |
| **Verdict** | **SELL / AVOID** |

Run `python src/run_valuation.py` to reproduce this report and the accompanying chart from scratch.

## Methodology

### 1. Inputs — The EDGAR Mandate
All financial inputs are sourced directly from primary SEC filings (10-K, 10-Q) — never from financial media aggregators. See `src/financials.py`.

### 2. The DCF Value Funnel
Revenue is projected forward, shrunk through operating-margin friction and a flat CapEx deduction to Free Cash Flow, discounted at the company's WACC, and combined with a terminal value (final-year FCF × exit P/E multiple) to produce an intrinsic value per share:

```
Top-Line Revenue
  → Operating Margin            (shrinks revenue to Operating Income)
  → Free Cash Flow              (flat annual CapEx deducted)
  → Discounted Present Value    (at WACC)
  → Terminal Value              (final-year FCF × Exit P/E, discounted back)
  → Intrinsic Value Per Share
```

Two scenarios ship out of the box (`src/dcf_model.py`):
- **Conservative Baseline** — 6.39% revenue CAGR, 32.0% operating margin, 23.2x exit P/E
- **Optimistic Bull Case** — 10.0% revenue CAGR, 33.0% operating margin, 30.0x exit P/E

### 3. The Peer Comparison Matrix
Relative valuation (P/E, D/E) is only meaningful against **structural** peers — companies with comparable operating leverage and revenue profiles — not just same-sector or same-market-cap names. For Apple, that means comparing against software/services platforms (Microsoft, Alphabet), not asset-heavy cyclical manufacturers. See `src/relative_valuation.py`.

### 4. The Gatekeeper Rule
The final verdict is mechanical, not discretionary:

```
Margin of Safety Price = Intrinsic Value × (1 − safety_margin)   [default: 30%]

Market Price ≤ Margin of Safety Price   →  BUY
Market Price ≤ Intrinsic Value          →  HOLD
Market Price >  Intrinsic Value          →  SELL / AVOID
```

This rule does not soften because a company has a strong balance sheet or a popular growth story — price discipline applies regardless of how good the underlying business is. See `src/verdict.py`.

## Repo structure

```
stockmarket2/
├── src/
│   ├── financials.py          # Layer 1 — raw SEC-filing inputs (CompanyFinancials)
│   ├── dcf_model.py            # Layer 2 — DCF engine + scenario assumptions
│   ├── relative_valuation.py   # Layer 3 — peer comparison matrix (P/E, D/E)
│   ├── verdict.py               # Layer 4 — Gatekeeper Rule (BUY/HOLD/SELL)
│   └── run_valuation.py        # Main entry point — generates the full report
├── docs/
│   └── slides/                 # Original project slide deck (reference material)
├── output/                     # Generated on each run (gitignored)
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup

```bash
git clone https://github.com/<your-username>/stockmarket2.git
cd stockmarket2
python3 -m venv venv
source venv/bin/activate          # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
cd src
python run_valuation.py
```

This prints the full Institutional Investment Report to the console and writes to `../output/`:
- `valuation_summary.csv` — key metrics and verdict in a flat CSV
- `valuation_chart.png` — bar chart comparing Margin-of-Safety price, both DCF scenarios, and current market price

## Valuing a different company

1. Add a new `CompanyFinancials` instance in `src/financials.py` with figures pulled directly from that company's 10-K/10-Q.
2. Add a peer dict (structural peers only — same operating-leverage profile) alongside `PEERS`.
3. Optionally define new `DCFAssumptions` scenarios in `src/dcf_model.py` if the growth/margin/multiple assumptions should differ from the Apple defaults.
4. Point `run_valuation.py`'s `main()` at the new company and re-run.

## Calibration note

This DCF implementation reproduces the project's published Conservative Baseline value ($232.02 vs. the source $231.04 — within 0.5%) and Margin-of-Safety price ($162.41 vs. $161.73 — within 0.5%) very closely, using a single consistent funnel formula. The Optimistic Bull Case comes out to $347.25 vs. the source $360.00 (~3.5% gap) under that same formula — likely a minor difference in how the original model scales CapEx or treats the terminal year in the higher-growth scenario. Rather than add scenario-specific fudge factors to force an exact match, the model keeps one formula across both scenarios so it stays trustworthy when applied to a new company.

## Disclaimer

This project is for personal research and educational purposes only. It is **not** financial advice. DCF models are highly sensitive to their input assumptions (growth rate, margin, discount rate, exit multiple) — small changes in any of these can swing the intrinsic value substantially. Verify all figures against the actual SEC filings and conduct independent due diligence before making any investment decision.

## License

All rights reserved — private use only. Not licensed for redistribution.
