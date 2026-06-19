"""
relative_valuation.py
----------------------
Layer 3 of the Fundamental Valuation engine: THE PEER COMPARISON MATRIX.

Compares a target company against structural peers (not just market-cap
or sector peers) on P/E, P/B-style leverage signals, and D/E ratio, per
the project's rule: "Valid relative valuation requires comparable
operating leverage and subscription-like revenue profiles."

For Apple, this means comparing against software/services platforms
(Microsoft, Alphabet) rather than asset-heavy cyclical manufacturers
(e.g. Ford) -- the high-margin Services segment is what justifies
Apple's premium multiple, so the peer set must share that profile for
the comparison to mean anything.
"""

from dataclasses import dataclass

from financials import CompanyFinancials


@dataclass
class PeerComparisonRow:
    ticker: str
    name: str
    price: float
    eps_ttm: float
    pe_ratio: float
    de_ratio_pct: float


def build_peer_comparison(target: CompanyFinancials, peers: dict) -> list:
    """
    Returns a list of PeerComparisonRow, with the target company first,
    so the resulting table/report can highlight where the target's
    multiple sits relative to its structural peer set.
    """
    target_eps = target.diluted_eps_ttm if target.diluted_eps_ttm is not None else target.diluted_eps
    rows = [
        PeerComparisonRow(
            ticker=target.ticker,
            name=target.name,
            price=target.current_market_price,
            eps_ttm=target_eps,
            pe_ratio=target.trailing_pe,
            de_ratio_pct=target.debt_to_equity * 100,
        )
    ]
    for ticker, data in peers.items():
        rows.append(
            PeerComparisonRow(
                ticker=ticker,
                name=data["name"],
                price=data["price"],
                eps_ttm=data["eps_ttm"],
                pe_ratio=data["pe"],
                de_ratio_pct=data["de_ratio"],
            )
        )
    return rows


def pe_premium_vs_peers(target_row: PeerComparisonRow, peer_rows: list) -> float:
    """
    Returns the target's P/E premium (%) over the average of the peer
    set's P/E ratios. Positive means the target trades at a premium.
    """
    if not peer_rows:
        return 0.0
    avg_peer_pe = sum(r.pe_ratio for r in peer_rows) / len(peer_rows)
    return (target_row.pe_ratio / avg_peer_pe - 1) * 100
