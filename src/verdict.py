"""
verdict.py
----------
Layer 4: THE GATEKEEPER RULE -- final investment verdict.

Combines the DCF intrinsic value, the Margin of Safety rule, and the
current market price into a single mechanical BUY / HOLD / SELL
verdict. The rule is intentionally rigid: it does not get softer
because a company has "a pristine balance sheet" or a popular growth
narrative -- price discipline applies regardless of however good the
underlying business is.

    Margin of Safety price = Intrinsic Value x (1 - safety_margin)

    If Market Price <= Margin of Safety price  -> BUY
    If Market Price <= Intrinsic Value          -> HOLD (fairly valued, no discount)
    If Market Price >  Intrinsic Value           -> SELL / AVOID (overvalued)
"""

from dataclasses import dataclass

from dcf_model import DCFResult, margin_of_safety_price


@dataclass
class Verdict:
    rating: str               # "BUY", "HOLD", or "SELL/AVOID"
    market_price: float
    intrinsic_value: float
    max_purchase_price: float
    premium_to_intrinsic_pct: float
    premium_to_max_purchase_pct: float
    rationale: str


def evaluate(market_price: float, dcf_result: DCFResult, safety_margin: float = 0.30) -> Verdict:
    intrinsic = dcf_result.intrinsic_value_per_share
    max_price = margin_of_safety_price(intrinsic, safety_margin)

    premium_to_intrinsic = (market_price / intrinsic - 1) * 100
    premium_to_max = (market_price / max_price - 1) * 100

    if market_price <= max_price:
        rating = "BUY"
        rationale = (
            f"Market price (${market_price:,.2f}) sits at or below the "
            f"{safety_margin*100:.0f}% Margin-of-Safety threshold "
            f"(${max_price:,.2f}) for the '{dcf_result.label}' scenario. "
            "The discount provides a buffer against forecasting error."
        )
    elif market_price <= intrinsic:
        rating = "HOLD"
        rationale = (
            f"Market price (${market_price:,.2f}) is below modeled intrinsic "
            f"value (${intrinsic:,.2f}) under '{dcf_result.label}', but does "
            f"not clear the {safety_margin*100:.0f}% Margin-of-Safety threshold "
            f"(${max_price:,.2f}). Fairly valued, but no discount to act on."
        )
    else:
        rating = "SELL/AVOID"
        rationale = (
            f"Market price (${market_price:,.2f}) is a "
            f"{premium_to_intrinsic:+.2f}% premium to modeled intrinsic value "
            f"(${intrinsic:,.2f}) under '{dcf_result.label}', and a "
            f"{premium_to_max:+.2f}% premium to the Margin-of-Safety max purchase "
            f"price (${max_price:,.2f}). Current pricing leaves no protection "
            "against downside risk."
        )

    return Verdict(
        rating=rating,
        market_price=market_price,
        intrinsic_value=intrinsic,
        max_purchase_price=max_price,
        premium_to_intrinsic_pct=premium_to_intrinsic,
        premium_to_max_purchase_pct=premium_to_max,
        rationale=rationale,
    )
