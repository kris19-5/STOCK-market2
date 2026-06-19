"""
run_valuation.py
------------------
Main entry point. Runs the full Fundamental Valuation & Financial
Modeling pipeline:

    financials.py            (Layer 1: raw SEC-filing inputs)
      -> dcf_model.py          (Layer 2: intrinsic value engine)
      -> relative_valuation.py (Layer 3: peer comparison matrix)
      -> verdict.py             (Layer 4: Gatekeeper Rule verdict)

...and prints an Institutional Investment Report to the console, plus
saves a CSV summary and a DCF scenario chart to ../output/.

USAGE:
    cd src
    python run_valuation.py

To value a different company, build a new CompanyFinancials in
financials.py (or pass one in directly) and new DCFAssumptions in
dcf_model.py, then call the same pipeline below.
"""

import os
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from financials import AAPL_Q2_FY2026, PEERS
from dcf_model import run_dcf, CONSERVATIVE_BASELINE, OPTIMISTIC_BULL_CASE
from relative_valuation import build_peer_comparison, pe_premium_vs_peers
from verdict import evaluate

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def main():
    company = AAPL_Q2_FY2026

    # --- Layer 2: DCF under both scenarios ---
    conservative = run_dcf(company, CONSERVATIVE_BASELINE)
    bull_case = run_dcf(company, OPTIMISTIC_BULL_CASE)

    # --- Layer 3: relative valuation ---
    peer_rows = build_peer_comparison(company, PEERS)
    target_row, peers_only = peer_rows[0], peer_rows[1:]
    pe_premium = pe_premium_vs_peers(target_row, peers_only)

    # --- Layer 4: verdict (using the conservative scenario, per project convention) ---
    verdict = evaluate(company.current_market_price, conservative)

    # ---------------- Console report ----------------
    print("=" * 78)
    print(f"INSTITUTIONAL INVESTMENT REPORT — {company.name} ({company.ticker})")
    print(f"Reference Date: {company.reference_date}  |  Period: {company.period_label}")
    print("=" * 78)

    print("\n--- Q2 SNAPSHOT (from 10-Q) ---")
    print(f"Net Sales:          ${company.net_sales:,.0f}M ({company.net_sales_yoy_pct:+.0f}% YoY)")
    print(f"Gross Margin:       ${company.gross_margin:,.0f}M ({company.gross_margin_pct:.1f}%)")
    print(f"Operating Income:   ${company.operating_income:,.0f}M")
    print(f"Net Income:         ${company.net_income:,.0f}M")
    print(f"Diluted EPS:        ${company.diluted_eps:.2f}")
    print(f"Total Assets:       ${company.total_assets:,.0f}M")
    print(f"Shareholders Equity:${company.shareholders_equity:,.0f}M")
    print(f"D/E Ratio:          {company.debt_to_equity*100:.2f}%  (Net cash position: ${-company.net_debt:,.0f}M)")

    print("\n--- DCF SCENARIOS ---")
    for r in (conservative, bull_case):
        print(f"{r.label:24s} -> Intrinsic Value: ${r.intrinsic_value_per_share:,.2f}/share")

    print("\n--- PEER COMPARISON MATRIX ---")
    print(f"{'Ticker':8s}{'Price':>12s}{'EPS (TTM)':>12s}{'P/E':>10s}{'D/E':>10s}")
    for row in peer_rows:
        print(f"{row.ticker:8s}${row.price:>10,.2f}  ${row.eps_ttm:>9.2f}  {row.pe_ratio:>8.2f}x  {row.de_ratio_pct:>8.2f}%")
    print(f"\n{company.ticker} trades at a {pe_premium:+.1f}% P/E premium to the structural peer average.")

    print("\n--- GATEKEEPER RULE VERDICT ---")
    print(f"Current Market Price:      ${verdict.market_price:,.2f}")
    print(f"Modeled Intrinsic Value:   ${verdict.intrinsic_value:,.2f}  ({conservative.label})")
    print(f"Max Purchase Price (MoS):  ${verdict.max_purchase_price:,.2f}")
    print(f"\n>>> VERDICT: {verdict.rating} <<<")
    print(verdict.rationale)
    print("=" * 78)

    # ---------------- Save CSV summary ----------------
    csv_path = os.path.join(OUTPUT_DIR, "valuation_summary.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Metric", "Value"])
        writer.writerow(["Ticker", company.ticker])
        writer.writerow(["Reference Date", company.reference_date])
        writer.writerow(["Current Market Price", f"{company.current_market_price:.2f}"])
        writer.writerow(["Conservative Intrinsic Value", f"{conservative.intrinsic_value_per_share:.2f}"])
        writer.writerow(["Bull Case Intrinsic Value", f"{bull_case.intrinsic_value_per_share:.2f}"])
        writer.writerow(["Margin of Safety Max Price", f"{verdict.max_purchase_price:.2f}"])
        writer.writerow(["Verdict", verdict.rating])
        writer.writerow(["Premium to Intrinsic (%)", f"{verdict.premium_to_intrinsic_pct:.2f}"])
        writer.writerow(["PE Premium vs Peers (%)", f"{pe_premium:.2f}"])
    print(f"\nSaved: {csv_path}")

    # ---------------- Save chart ----------------
    fig, ax = plt.subplots(figsize=(9, 5.5))
    labels = ["Margin of\nSafety Price", "Conservative\nIntrinsic Value", "Bull Case\nIntrinsic Value", "Current\nMarket Price"]
    values = [verdict.max_purchase_price, conservative.intrinsic_value_per_share,
              bull_case.intrinsic_value_per_share, company.current_market_price]
    colors = ["#1B7A43", "#6FAE6F", "#D9A441", "#B3261E"]

    bars = ax.bar(labels, values, color=colors, edgecolor="black", linewidth=0.6)
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 5, f"${val:,.2f}",
                 ha="center", fontsize=10, fontweight="bold")

    ax.set_ylabel("Price per Share ($)")
    ax.set_title(f"{company.name} ({company.ticker}) — Valuation Snapshot, {company.reference_date}")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()

    chart_path = os.path.join(OUTPUT_DIR, "valuation_chart.png")
    fig.savefig(chart_path, dpi=150)
    print(f"Saved: {chart_path}")

    return conservative, bull_case, verdict


if __name__ == "__main__":
    main()
