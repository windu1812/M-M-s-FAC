"""Tests of creditlens/insights.py: trend alerts and group medians (2026-12-01).

Expected values are worked out by hand in the comments (AGENTS.md, rule 5) and recorded as CALC17 and CALC18 in
docs/acceptance.md. The small display tables below are SAMPLE DATA written by hand, in the format of
display.display_table.
"""

import math

import pandas as pd
import pytest

from creditlens import flags, insights

THRESHOLDS = flags.load_thresholds()
LABELS = {"current_ratio": "Current ratio", "net_debt_to_ebitda": "Net debt / EBITDA",
          "net_debt_to_ebitda_incl_leases": "Net debt / EBITDA, incl. leases", "free_cash_flow": "Free cash flow",
          "ebitda": "EBITDA", "debt_to_equity": "Debt / equity"}
UNITS = {"current_ratio": "x", "net_debt_to_ebitda": "x", "net_debt_to_ebitda_incl_leases": "x",
         "free_cash_flow": "USD m", "ebitda": "USD m", "debt_to_equity": "x"}


def rows(ticker: str, metric: str, values: dict) -> list[dict]:
    """Display rows of one ticker and metric; ``values`` maps fiscal year -> (value, text); None = not available."""
    out = []
    for year, shown in values.items():
        value, text = shown if shown else (math.nan, "not available: D&A not reported")
        out.append({"ticker": ticker, "company": f"{ticker} Inc (SAMPLE DATA)", "fiscal_year": year,
                    "period_end": f"{year}-12-31", "metric": metric, "label": LABELS[metric], "unit": UNITS[metric],
                    "value": value, "text": text, "status": "ok" if shown else "not available", "flag": "",
                    "reason": ""})
    return out


def table(*groups: list[dict]) -> pd.DataFrame:
    return pd.DataFrame([row for group in groups for row in group])


# --- Trend alerts (CALC17) --------------------------------------------------------------------------------


def test_a_ratio_worse_three_years_in_a_row_is_an_alert():
    # Current ratio, higher is better: 1.75 > 1.58 > 1.42 > 1.25: worse in FY2024, FY2025 and FY2026.
    display = table(rows("TRND", "current_ratio", {2023: (1.75, "1.75x"), 2024: (1.58, "1.58x"),
                                                    2025: (1.42, "1.42x"), 2026: (1.25, "1.25x")}))

    alerts = insights.trend_alerts(display, THRESHOLDS)

    assert [a.text for a in alerts] == ["Current ratio worse 3 years in a row: 1.75x in FY2023 → 1.25x in FY2026"]
    assert (alerts[0].ticker, alerts[0].metric, alerts[0].years) == ("TRND", "current_ratio", 3)


def test_two_years_in_a_row_is_enough_and_lower_is_better_counts_a_rise():
    # Net debt / EBITDA, lower is better: 1.00 < 1.50 < 2.50: worse in FY2025 and FY2026.
    display = table(rows("TRND", "net_debt_to_ebitda", {2024: (1.0, "1.00x"), 2025: (1.5, "1.50x"),
                                                         2026: (2.5, "2.50x")}))

    assert [a.text for a in insights.trend_alerts(display, THRESHOLDS)] == [
        "Net debt / EBITDA worse 2 years in a row: 1.00x in FY2024 → 2.50x in FY2026"]


@pytest.mark.parametrize("values", [
    {2025: (1.50, "1.50x"), 2026: (1.40, "1.40x")},  # worse only once
    {2024: (1.20, "1.20x"), 2025: (1.40, "1.40x"), 2026: (1.60, "1.60x")},  # better each year
    {2024: (1.50, "1.50x"), 2025: (1.40, "1.40x"), 2026: (1.40, "1.40x")},  # the same shown value is not worse
    {2023: (1.80, "1.80x"), 2024: None, 2025: (1.60, "1.60x"), 2026: (1.40, "1.40x")},  # a gap stops the run
    {2024: (1.60, "1.60x"), 2025: (1.40, "1.40x"), 2026: None},  # no value in the latest year
])
def test_no_alert_without_two_consecutive_worse_years_ending_in_the_latest_one(values):
    display = table(rows("TRND", "current_ratio", values))

    assert insights.trend_alerts(display, THRESHOLDS) == []


def test_the_same_shown_value_is_not_worse_when_lower_is_better():
    # Net debt / EBITDA 1.00 -> 1.50 (worse) -> 1.50 (the same): only one worse year.
    display = table(rows("TRND", "net_debt_to_ebitda", {2024: (1.0, "1.00x"), 2025: (1.5, "1.50x"),
                                                         2026: (1.5, "1.50x")}))

    assert insights.trend_alerts(display, THRESHOLDS) == []


def test_a_year_missing_from_the_table_stops_the_run():
    # FY2024 absent (no 10-K figures): FY2023 -> FY2025 are not consecutive years.
    display = table(rows("TRND", "current_ratio", {2023: (1.8, "1.80x"), 2025: (1.6, "1.60x"), 2026: (1.4, "1.40x")}))

    assert insights.trend_alerts(display, THRESHOLDS) == []


def test_amounts_are_never_trend_alerts():
    display = table(rows("TRND", "ebitda", {2024: (900, "900 USD m"), 2025: (800, "800 USD m"),
                                             2026: (700, "700 USD m")}))

    assert insights.trend_alerts(display, THRESHOLDS) == []


def test_the_debt_definition_picks_the_debt_based_ratio():
    rising = {2024: (1.0, "1.00x"), 2025: (1.5, "1.50x"), 2026: (2.5, "2.50x")}
    falling = {2024: (2.5, "2.50x"), 2025: (1.5, "1.50x"), 2026: (1.0, "1.00x")}
    display = table(rows("TRND", "net_debt_to_ebitda", falling), rows("TRND", "net_debt_to_ebitda_incl_leases", rising))

    assert insights.trend_alerts(display, THRESHOLDS, incl_leases=False) == []
    assert [a.metric for a in insights.trend_alerts(display, THRESHOLDS, incl_leases=True)] == [
        "net_debt_to_ebitda_incl_leases"]


# --- Group medians (CALC18) -----------------------------------------------------------------------------


def latest(ticker: str, metric: str, value, year: int = 2026) -> list[dict]:
    text = None if value is None else (value, f"{value:.2f}x" if UNITS[metric] == "x" else f"{value:,.0f} USD m")
    return rows(ticker, metric, {year: text})


def test_median_of_two_companies_is_their_average_rounded_as_on_screen():
    # Current ratio: (1.25 + 1.50) / 2 = 1.375 -> 1.38x (a half rounds up, as in Excel).
    display = table(latest("ALFA", "current_ratio", 1.50), latest("BETA", "current_ratio", 1.25))

    assert insights.group_median(display, "current_ratio") == pytest.approx(1.38)


def test_median_of_three_companies_is_the_middle_value():
    display = table(latest("ALFA", "current_ratio", 1.50), latest("BETA", "current_ratio", 0.80),
                    latest("GAMA", "current_ratio", 1.20))

    assert insights.group_median(display, "current_ratio") == pytest.approx(1.20)


def test_median_uses_each_company_latest_fiscal_year():
    # ALFA: FY2025 2.00, FY2026 1.50 -> 1.50 counts; BETA 0.80 -> (1.50 + 0.80) / 2 = 1.15.
    display = table(rows("ALFA", "current_ratio", {2025: (2.0, "2.00x"), 2026: (1.5, "1.50x")}),
                    latest("BETA", "current_ratio", 0.80, year=2025))

    assert insights.group_median(display, "current_ratio") == pytest.approx(1.15)


def test_no_median_with_fewer_than_two_values():
    display = table(latest("ALFA", "current_ratio", 1.50), latest("BETA", "current_ratio", None))

    assert insights.group_median(display, "current_ratio") is None


def test_median_table_lists_the_six_flagged_ratios_with_their_counts():
    # FCF: ALFA 1,100 and BETA -150 -> (1,100 - 150) / 2 = 475 USD m; Net debt / EBITDA: only ALFA has a value.
    display = table(latest("ALFA", "free_cash_flow", 1100), latest("BETA", "free_cash_flow", -150),
                    latest("ALFA", "net_debt_to_ebitda", 1.42), latest("BETA", "net_debt_to_ebitda", None),
                    latest("ALFA", "current_ratio", 1.50), latest("BETA", "current_ratio", 0.80))

    medians = insights.median_table(display, incl_leases=False).set_index("Ratio")

    assert list(medians.columns) == ["Unit", "Group median", "Companies with a value"]
    assert medians.loc["Free cash flow", "Group median"] == "475 USD m"
    assert medians.loc["Current ratio", "Group median"] == "1.15x"
    assert medians.loc["Current ratio", "Companies with a value"] == "2 of 2"
    assert medians.loc["Net debt / EBITDA", "Group median"] == "n/a (fewer than 2 values)"
    assert medians.loc["Net debt / EBITDA", "Companies with a value"] == "1 of 2"
