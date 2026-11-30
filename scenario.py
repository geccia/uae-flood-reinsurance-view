"""Illustrative cat XL scenario for the April 2024 UAE flood.

Market loss figures are public broker estimates (Gallagher Re, June 2024).
Market share and programme structure are ASSUMPTIONS, not real data.
"""
import pandas as pd

# UAE property insured loss, April 2024 floods, USD m (Gallagher Re estimate range)
MARKET_LOSS_USD_M = {"Low": 1800, "Mid": 2050, "High": 2300}

# Illustrative property cat XL programme, USD m: (name, attachment, limit)
PROGRAMME = [
    ("Layer 1", 15, 15),   # 15 xs 15
    ("Layer 2", 30, 30),   # 30 xs 30
    ("Layer 3", 60, 60),   # 60 xs 60
]


def layer_loss(loss, attachment, limit):
    """Loss to one XL layer: min(max(loss - attachment, 0), limit)."""
    return min(max(loss - attachment, 0), limit)


def apply_programme(gross_loss, programme=PROGRAMME):
    """Split a gross event loss into recoveries per layer and net retained loss."""
    result = {"Gross loss": gross_loss}
    recovered = 0
    for name, attachment, limit in programme:
        rec = layer_loss(gross_loss, attachment, limit)
        result[name] = rec
        recovered += rec
    result["Net retained"] = gross_loss - recovered
    result["Ceded %"] = recovered / gross_loss * 100 if gross_loss else 0
    return result


def run_scenarios(market_share, market_losses=MARKET_LOSS_USD_M, programme=PROGRAMME):
    """Results for each market loss scenario at a given market share (0-1)."""
    rows = []
    for scenario, market_loss in market_losses.items():
        r = apply_programme(market_loss * market_share, programme)
        r["Scenario"] = scenario
        r["Market loss"] = market_loss
        rows.append(r)
    cols = (["Scenario", "Market loss", "Gross loss"] + [p[0] for p in programme]
            + ["Net retained", "Ceded %"])
    return pd.DataFrame(rows)[cols]