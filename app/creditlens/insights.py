"""Trend alerts and group medians, read from the display table (2026-12-01).

* :func:`trend_alerts`: a flagged ratio that got worse 2 years in a row or more, up to the company's latest fiscal
  year ("Current ratio worse 3 years in a row: 1.75x in FY2023 → 1.25x in FY2026").
* :func:`group_median` and :func:`median_table`: the median of the companies shown, each at its latest fiscal year.

Both read the values as shown on screen (``display.display_table``), so a value that looks the same is never called
worse, and a median is rounded like every other number. Nothing is invented: a missing value stops a run of worse
years and is left out of a median.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass

import pandas as pd

from creditlens.display import format_number, metric_label
from creditlens.flags import LOWER_IS_BETTER, flagged_metrics, shown_value
from creditlens.ratios import INCL_LEASES

MIN_WORSE_YEARS = 2  # worse 2 years in a row (or more) up to the latest year: an alert
MIN_MEDIAN_VALUES = 2  # a median needs at least 2 companies with a value
NO_MEDIAN_TEXT = f"n/a (fewer than {MIN_MEDIAN_VALUES} values)"


@dataclass(frozen=True)
class TrendAlert:
    ticker: str
    metric: str
    years: int  # how many years in a row the ratio got worse
    text: str


def _worse(new: float, old: float, direction: str) -> bool:
    return new > old if direction == LOWER_IS_BETTER else new < old


def trend_alerts(display: pd.DataFrame, thresholds: dict, incl_leases: bool = False) -> list[TrendAlert]:
    """The flagged ratios (of the selected debt definition) that got worse at least ``MIN_WORSE_YEARS`` years in a
    row, ending at the company's latest fiscal year; in the order of the companies, then of the ratios.

    A year counts only next to the previous fiscal year (no gap) and when both have a value; equal shown values are
    not "worse". The direction (lower or higher is better) comes from the thresholds file.
    """
    alerts = []
    for ticker, company in display.groupby("ticker", sort=False):
        latest_year = int(company["fiscal_year"].max())
        for metric in flagged_metrics(incl_leases):
            rule = thresholds.get(metric.removesuffix(INCL_LEASES))
            rows = company[company["metric"] == metric].set_index("fiscal_year").sort_index()
            if rule is None or latest_year not in rows.index:
                continue
            year, run = latest_year, 0
            while (year - 1 in rows.index and pd.notna(rows.loc[year, "value"])
                   and pd.notna(rows.loc[year - 1, "value"])
                   and _worse(rows.loc[year, "value"], rows.loc[year - 1, "value"], rule["direction"])):
                run, year = run + 1, year - 1
            if run >= MIN_WORSE_YEARS:
                first, last = rows.loc[year], rows.loc[latest_year]
                text = (f"{metric_label(metric)} worse {run} years in a row: "
                        f"{first['text']} in FY{year} → {last['text']} in FY{latest_year}")
                alerts.append(TrendAlert(ticker, metric, run, text))
    return alerts


def _latest_values(display: pd.DataFrame, metric: str) -> pd.Series:
    """Each company's value of ``metric`` at its latest fiscal year (NaN when not available)."""
    latest_year = display.groupby("ticker", sort=False)["fiscal_year"].transform("max")
    rows = display[(display["metric"] == metric) & (display["fiscal_year"] == latest_year)]
    return rows.set_index("ticker")["value"]


def group_median(display: pd.DataFrame, metric: str) -> float | None:
    """The median of ``metric`` over the companies shown, each at its latest fiscal year, rounded as on screen;
    None with fewer than ``MIN_MEDIAN_VALUES`` values."""
    rows = display[display["metric"] == metric]
    values = _latest_values(display, metric).dropna()
    if len(values) < MIN_MEDIAN_VALUES or rows.empty:
        return None
    return shown_value(statistics.median(values.tolist()), rows.iloc[0]["unit"])


def median_table(display: pd.DataFrame, incl_leases: bool = False) -> pd.DataFrame:
    """One row per flagged ratio: its unit, the group median as shown, and how many companies have a value."""
    companies = display["ticker"].nunique()
    rows = []
    for metric in flagged_metrics(incl_leases):
        metric_rows = display[display["metric"] == metric]
        unit = metric_rows.iloc[0]["unit"] if not metric_rows.empty else ""
        median = group_median(display, metric)
        counted = int(_latest_values(display, metric).notna().sum()) if not metric_rows.empty else 0
        rows.append({
            "Ratio": metric_label(metric),
            "Unit": unit,
            "Group median": format_number(median, unit) if median is not None else NO_MEDIAN_TEXT,
            "Companies with a value": f"{counted} of {companies}",
        })
    return pd.DataFrame(rows, columns=["Ratio", "Unit", "Group median", "Companies with a value"])
