"""Tests of creditlens/stress.py: the earnings stress test (2026-12-01).

ALFA is the example company of docs/acceptance.md (FY2026: operating income 1,000, D&A 200, EBITDA 1,200, revenue
6,000, interest 125, net debt 1,700 with financial debt only). Expected values are worked out by hand (CALC19):

* -20 %: operating income 1,000 - 200 = 800, D&A 200 - 40 = 160, EBITDA 960;
  Net debt / EBITDA 1,700 / 960 = 1.7708 -> 1.77x green (<= 2.0); interest coverage 800 / 125 = 6.40x green
  (>= 6.0); EBITDA margin 960 / 6,000 = 16.0 % orange (< 20); D/E 1.53x orange, current ratio 1.50x and FCF 1,100
  unchanged. Alert: Orange, 2 orange flags.
* -30 %: operating income 700, D&A 140, EBITDA 840; Net debt / EBITDA 1,700 / 840 = 2.0238 -> 2.02x orange;
  coverage 700 / 125 = 5.60x orange; margin 840 / 6,000 = 14.0 % orange. Alert: Orange, 4 orange flags.
"""

import pandas as pd
import pytest

from creditlens import display, flags, stress
from creditlens.data.financials import build_financials
from creditlens.ratios import compute_ratios

import synthetic_company as sc

THRESHOLDS = flags.load_thresholds()


def screen(financials: pd.DataFrame):
    flagged = flags.apply_flags(compute_ratios(financials), THRESHOLDS)
    return flagged, display.display_table(flagged, financials)


@pytest.fixture(scope="module")
def alfa():
    return build_financials(sc.companyfacts("ALFA"), "ALFA")


def item(financials, name, year=2026):
    rows = financials[(financials["item"] == name) & (financials["fiscal_year"] == year)]
    return float(rows.iloc[0]["value"])


def test_stress_cuts_operating_income_and_da_only(alfa):
    stressed = stress.stress_financials(alfa, 20)

    # financials are in USD (the ratios turn amounts into USD m): 800 USD m = 800e6 USD
    assert item(stressed, "operating_income") == pytest.approx(800e6)
    assert item(stressed, "depreciation_amortization") == pytest.approx(160e6)
    assert item(stressed, "revenue") == item(alfa, "revenue") == 6000e6  # revenue and cash flows are not changed
    assert item(stressed, "operating_cash_flow") == item(alfa, "operating_cash_flow")
    assert item(alfa, "operating_income") == 1000e6  # the input is not changed


def test_a_loss_gets_bigger_under_stress():
    financials = pd.DataFrame([{"ticker": "LOSS", "fiscal_year": 2026, "item": "operating_income", "value": -300.0}])

    assert stress.stress_financials(financials, 20).iloc[0]["value"] == pytest.approx(-360)  # -300 - 20 % of 300


def test_no_cut_is_refused(alfa):
    with pytest.raises(ValueError, match="10, 20 or 30"):
        stress.stress_financials(alfa, 50)


def test_stress_table_compares_today_and_stressed_values(alfa):
    _, today = screen(alfa)
    _, stressed = screen(stress.stress_financials(alfa, 20))

    rows = stress.stress_table(today, stressed, "ALFA", 20).set_index("Ratio")

    assert list(rows.columns) == ["Unit", "Today", "Flag today", "EBITDA -20 %", "Flag under stress"]
    assert rows.loc["Net debt / EBITDA", ["Today", "EBITDA -20 %"]].tolist() == ["1.42x", "1.77x"]
    assert rows.loc["Interest coverage", ["Today", "EBITDA -20 %", "Flag under stress"]].tolist() == [
        "8.00x", "6.40x", "green"]
    assert rows.loc["EBITDA margin", ["Today", "Flag today", "EBITDA -20 %", "Flag under stress"]].tolist() == [
        "20.0 %", "green", "16.0 %", "orange"]
    assert rows.loc["Current ratio", "EBITDA -20 %"] == "1.50x"  # not earnings based: unchanged


@pytest.mark.parametrize("cut, expected", [
    (20, "Orange: 2 orange flags"),
    (30, "Orange: 4 orange flags"),
])
def test_alert_under_stress(alfa, cut, expected):
    flagged, _ = screen(stress.stress_financials(alfa, cut))

    assert flags.overall_alert(flagged, "ALFA").text == expected


def test_stress_follows_the_debt_definition(alfa):
    # Including leases: net debt 2,400 (CALC4b); -20 %: 2,400 / 960 = 2.50x orange.
    _, today = screen(alfa)
    _, stressed = screen(stress.stress_financials(alfa, 20))

    rows = stress.stress_table(today, stressed, "ALFA", 20, incl_leases=True).set_index("Ratio")

    assert rows.loc["Net debt / EBITDA, incl. leases", ["Today", "EBITDA -20 %", "Flag under stress"]].tolist() == [
        "2.00x", "2.50x", "orange"]
