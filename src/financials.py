"""
financials.py
-------------
Layer 1 of the Fundamental Valuation engine: RAW INPUTS.

Holds structured financial-statement data extracted directly from
primary SEC filings (10-K / 10-Q), per "The EDGAR Mandate" — never from
financial media aggregators or secondary sources.

This module is intentionally just data + a thin dataclass wrapper. The
DCF and relative-valuation logic lives in dcf_model.py and
relative_valuation.py respectively, so each piece can be tested,
swapped, or extended independently (e.g. add a second company without
touching any valuation math).
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CompanyFinancials:
    """
    A structured snapshot of a single company's financials, sourced
    directly from its SEC filings, for a given reference period.
    """
    ticker: str
    name: str
    reference_date: str          # e.g. "2026-05-22" -- the pricing/analysis date
    period_label: str            # e.g. "Three Months Ended March 28, 2026"

    # --- Income statement (period figures, in $ millions unless noted) ---
    net_sales: float
    net_sales_yoy_pct: float
    gross_margin: float          # in $ millions
    gross_margin_pct: float
    operating_income: float
    net_income: float
    diluted_eps: float            # quarterly diluted EPS, as reported in the period's 10-Q

    # --- Balance sheet (point-in-time, in $ millions) ---
    total_assets: float
    total_liabilities: float
    shareholders_equity: float
    total_debt: float
    cash_and_equivalents: float

    # --- Share structure ---
    diluted_shares_outstanding: float   # in thousands, per filing convention

    # --- Market data (as of reference_date) ---
    current_market_price: float
    market_cap: Optional[float] = None
    diluted_eps_ttm: Optional[float] = None  # trailing-twelve-month EPS, used for P/E ratio

    # --- Valuation model inputs ---
    wacc: float = 0.099           # discount rate (Weighted Average Cost of Capital)

    @property
    def net_debt(self) -> float:
        return self.total_debt - self.cash_and_equivalents

    @property
    def debt_to_equity(self) -> float:
        return self.total_debt / self.shareholders_equity

    @property
    def trailing_pe(self) -> float:
        """
        TTM P/E ratio. Uses diluted_eps_ttm if provided (the correct basis
        for a P/E ratio); falls back to the quarterly diluted_eps otherwise,
        which will understate the multiple by roughly 4x for most companies.
        """
        eps_basis = self.diluted_eps_ttm if self.diluted_eps_ttm is not None else self.diluted_eps
        return self.current_market_price / eps_basis

    @property
    def pb_ratio(self) -> float:
        book_value_per_share = self.shareholders_equity * 1_000_000 / (
            self.diluted_shares_outstanding * 1_000
        )
        return self.current_market_price / book_value_per_share


# ---------------------------------------------------------------------
# WORKED EXAMPLE: Apple Inc. (AAPL), Q2 FY2026 10-Q
# Figures transcribed directly from the project's source filings.
# ---------------------------------------------------------------------

AAPL_Q2_FY2026 = CompanyFinancials(
    ticker="AAPL",
    name="Apple Inc.",
    reference_date="2026-05-22",
    period_label="Three Months Ended March 28, 2026",
    net_sales=111_180.0,
    net_sales_yoy_pct=17.0,
    gross_margin=54_780.0,
    gross_margin_pct=49.3,
    operating_income=35_880.0,
    net_income=29_570.0,
    diluted_eps=2.01,
    total_assets=371_080.0,
    total_liabilities=264_590.0,
    shareholders_equity=106_490.0,
    total_debt=84_710.0,
    cash_and_equivalents=45_572.0,
    diluted_shares_outstanding=14_725_873.0,  # thousands -> ~14.73B shares
    current_market_price=308.82,
    diluted_eps_ttm=8.27,  # TTM EPS -> P/E of 37.36x, matching the peer comparison table
    wacc=0.099,
)

# Peer comparison set (structural peers: software/services platforms,
# not asset-heavy cyclical manufacturers -- see project rationale)
PEERS = {
    "MSFT": {"name": "Microsoft Corp.", "price": 418.57, "eps_ttm": 16.79, "pe": 24.93, "de_ratio": 30.30},
    "GOOGL": {"name": "Alphabet Inc.", "price": 379.38, "eps_ttm": 13.00, "pe": 29.21, "de_ratio": 18.90},
}
