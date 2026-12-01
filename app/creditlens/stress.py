"""Earnings stress test: what the ratios and flags would be if earnings fell (2026-12-01).

The scenario: operating income and D&A each fall by 10, 20 or 30 % of their size, so EBITDA falls by the same
percentage (a loss gets bigger, never smaller). Revenue, debt, cash, the balance sheet and cash flows are not
changed. The stressed figures then go through the same tested code as the real ones (``compute_ratios``,
``apply_flags``, ``display_table``): this module only changes the two inputs and lines up the results.

It is a simple sensitivity, not a forecast: it shows how close each ratio is to its limit.
"""

from __future__ import annotations

import pandas as pd

from creditlens.display import NO_FLAG_TEXT, metric_label
from creditlens.flags import flagged_metrics

STRESS_CUTS = [10, 20, 30]  # percent
DEFAULT_CUT = 20
EARNINGS_ITEMS = ["operating_income", "depreciation_amortization"]


def stress_financials(financials: pd.DataFrame, cut: int) -> pd.DataFrame:
    """A copy of ``financials`` where operating income and D&A fall by ``cut`` % of their size."""
    if cut not in STRESS_CUTS:
        raise ValueError(f"stress_financials: the cut must be 10, 20 or 30 (percent), not {cut!r}.")
    stressed = financials.copy()
    earnings = stressed["item"].isin(EARNINGS_ITEMS) & stressed["value"].notna()
    values = stressed.loc[earnings, "value"].astype(float)
    stressed.loc[earnings, "value"] = values - cut / 100 * values.abs()
    return stressed


def column_name(cut: int) -> str:
    return f"EBITDA -{cut} %"


def stress_table(today: pd.DataFrame, stressed: pd.DataFrame, ticker: str, cut: int,
                 incl_leases: bool = False) -> pd.DataFrame:
    """The flagged ratios of ``ticker`` at its latest fiscal year: today and under stress, as shown on screen.

    Args:
        today, stressed: display tables (``display.display_table``) of the real and the stressed figures.
        ticker: the company.
        cut: the stress in percent (for the column title).
        incl_leases: the selected debt definition.
    """
    def latest(display: pd.DataFrame) -> pd.DataFrame:
        company = display[display["ticker"] == ticker]
        return company[company["fiscal_year"] == company["fiscal_year"].max()].set_index("metric")

    now, then = latest(today), latest(stressed)
    rows = []
    for metric in flagged_metrics(incl_leases):
        if metric not in now.index:
            continue
        rows.append({
            "Ratio": metric_label(metric),
            "Unit": now.loc[metric, "unit"],
            "Today": now.loc[metric, "text"],
            "Flag today": now.loc[metric, "flag"] or NO_FLAG_TEXT,
            column_name(cut): then.loc[metric, "text"],
            "Flag under stress": then.loc[metric, "flag"] or NO_FLAG_TEXT,
        })
    return pd.DataFrame(rows, columns=["Ratio", "Unit", "Today", "Flag today", column_name(cut), "Flag under stress"])
